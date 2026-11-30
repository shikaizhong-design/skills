#!/usr/bin/env python3
"""Local SoL-Pi-inspired observations; no Pi, model API, or shell bypass."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import subprocess
import sys
import uuid

PAGE_MAX = 16384
PREVIEW = 3072


def emit(value):
    print(json.dumps(value, ensure_ascii=True))


def private_dir(path):
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.is_symlink() or not path.is_dir():
        raise ValueError("archive directory must not be a symlink")
    return path


def store_path(explicit):
    if explicit:
        return Path(explicit).expanduser().absolute()
    base = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    root = base / "sol-pi-observations"
    session = os.environ.get("CODEX_THREAD_ID")
    scope = hashlib.sha256(session.encode()).hexdigest()[:24] if session else "standalone"
    return root / scope


def create_archive(root):
    private_dir(root)
    handle = uuid.uuid4().hex
    folder = root / handle
    folder.mkdir(mode=0o700)
    return handle, folder


def open_new(path):
    return os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb")


def open_regular(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        raise ValueError("expected a regular file")
    return os.fdopen(fd, "rb")


def seal(source, folder, extra):
    # Snapshot the finite foreground result, even if a child kept the source fd.
    digest = hashlib.sha256()
    with open_regular(source) as src, open_new(folder / "output.bin") as dst:
        remaining = os.fstat(src.fileno()).st_size
        size = remaining
        while remaining:
            chunk = src.read(min(1024 * 1024, remaining))
            if not chunk:
                raise ValueError("source changed while being archived")
            dst.write(chunk)
            digest.update(chunk)
            remaining -= len(chunk)
    meta = {"version": 1, "sha256": digest.hexdigest(), "bytes": size, **extra}
    with open_new(folder / "metadata.json") as dst:
        dst.write(json.dumps(meta).encode())
    return meta


def load_archive(root, handle):
    if not re.fullmatch(r"[0-9a-f]{32}", handle):
        raise ValueError("invalid handle")
    folder = root / handle
    if root.is_symlink() or folder.is_symlink():
        raise ValueError("archive directory must not be a symlink")
    with open_regular(folder / "metadata.json") as src:
        meta = json.load(src)
    digest = hashlib.sha256()
    size = 0
    with open_regular(folder / "output.bin") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            digest.update(chunk)
            size += len(chunk)
    if digest.hexdigest() != meta["sha256"] or size != meta["bytes"]:
        raise ValueError("archive integrity check failed")
    return folder, meta


def page(folder, offset, length):
    with open_regular(folder / "output.bin") as src:
        src.seek(offset)
        raw = src.read(length)
    result = {"offset": offset, "bytes": len(raw), "next_offset": offset + len(raw)}
    try:
        result.update(text=raw.decode("utf-8"), text_exact=True)
    except UnicodeDecodeError:
        result.update(text=raw.decode("utf-8", errors="replace"), text_exact=False,
                      base64=base64.b64encode(raw).decode("ascii"))
    return result


def receipt(root, handle, folder, meta):
    size = meta["bytes"]
    pages = [page(folder, 0, min(size, PREVIEW * 2))] if size <= PREVIEW * 2 else [
        page(folder, 0, PREVIEW), page(folder, size - PREVIEW, PREVIEW)]
    return {"handle": handle, "store": str(root), **meta,
            "preview_only": size > PREVIEW * 2, "previews": pages}


def run(args, root):
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        raise ValueError("run requires a command after --")
    handle, folder = create_archive(root)
    capture = folder / "capture.tmp"
    process = None
    interrupted = None
    sealed = False
    previous = {}

    def stop(signum, _frame):
        nonlocal interrupted
        interrupted = signum
        proc = process
        if proc is not None and proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass

    try:
        for signum in (signal.SIGINT, signal.SIGTERM):
            previous[signum] = signal.signal(signum, stop)
        with open_new(capture) as output:
            try:
                process = subprocess.Popen(command, stdout=output, stderr=subprocess.STDOUT,
                                           start_new_session=True)
            except OSError as error:
                output.write(str(error).encode())
                code, state = 127, "launch_failed"
            else:
                if interrupted is not None:
                    stop(interrupted, None)
                try:
                    try:
                        status = process.wait(timeout=args.timeout)
                        code = status if status >= 0 else 128 - status
                        state = "completed"
                    except subprocess.TimeoutExpired:
                        stop(signal.SIGALRM, None)
                        try:
                            process.wait(timeout=5)
                            code, state = 124, "timed_out"
                        except subprocess.TimeoutExpired:
                            code, state = 124, "kill_failed"
                    if interrupted in (signal.SIGINT, signal.SIGTERM) and state != "kill_failed":
                        code, state = 128 + interrupted, "interrupted"
                finally:
                    if process is not None and process.poll() is None:
                        try:
                            os.killpg(process.pid, signal.SIGKILL)
                        except (ProcessLookupError, PermissionError):
                            pass
                        try:
                            process.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            pass
                    process = None
        meta = seal(capture, folder, {"exit_code": code, "state": state})
        sealed = True
        capture.unlink(missing_ok=True)
        emit(receipt(root, handle, folder, meta))
        return code
    finally:
        for signum, handler in previous.items():
            signal.signal(signum, handler)
        if not sealed:
            shutil.rmtree(folder, ignore_errors=True)


def pack(args, root):
    handle, folder = create_archive(root)
    sealed = False
    try:
        meta = seal(Path(args.path), folder, {"exit_code": None, "state": "imported"})
        sealed = True
    finally:
        if not sealed:
            shutil.rmtree(folder, ignore_errors=True)
    emit(receipt(root, handle, folder, meta))
    return 0


def recall(args, root):
    folder, meta = load_archive(root, args.handle)
    if args.offset > meta["bytes"]:
        raise ValueError("offset exceeds archive length")
    result = page(folder, args.offset, args.length)
    emit({"handle": args.handle, "sha256": meta["sha256"], **result,
          "eof": result["next_offset"] == meta["bytes"]})
    return 0


def verify(args, root):
    with open_regular(Path(args.receipt)) as src:
        data = json.load(src)
    folder, meta = load_archive(root, data["handle"])
    if data["sha256"] != meta["sha256"]:
        raise ValueError("receipt refers to a different archive hash")
    quotes = data["quotes"]
    if not isinstance(quotes, list) or not 1 <= len(quotes) <= 100:
        raise ValueError("receipt requires 1 to 100 exact quotes")
    with open_regular(folder / "output.bin") as src:
        for index, quote in enumerate(quotes):
            offset, text = quote["offset"], quote["text"]
            if type(offset) is not int or not 0 <= offset <= 2**63 - 1 or not isinstance(text, str) or not text:
                raise ValueError("invalid quote offset or text")
            raw = text.encode("utf-8")
            if len(raw) > PAGE_MAX:
                raise ValueError("quote exceeds maximum byte length")
            src.seek(offset)
            if src.read(len(raw)) != raw:
                raise ValueError("quote %d does not match archived bytes" % index)
    emit({"handle": data["handle"], "sha256": meta["sha256"],
          "quote_integrity_verified": True, "quotes_verified": len(quotes),
          "semantic_correctness_verified": False, "coverage_verified": False})
    return 0


def integer(low, high):
    def convert(value):
        number = int(value)
        if not low <= number <= high:
            raise argparse.ArgumentTypeError("must be between %d and %d" % (low, high))
        return number
    return convert


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", help="archive directory; defaults to current Codex task")
    commands = parser.add_subparsers(dest="action", required=True)
    command = commands.add_parser("run", help="run a foreground command and archive combined output")
    command.add_argument("--timeout", type=integer(1, 86400), default=120)
    command.add_argument("command", nargs=argparse.REMAINDER)
    command = commands.add_parser("pack", help="snapshot an existing diagnostic log")
    command.add_argument("path")
    command = commands.add_parser("recall", help="read an exact bounded byte page")
    command.add_argument("handle")
    command.add_argument("--offset", type=integer(0, 2**63 - 1), default=0)
    command.add_argument("--length", type=integer(1, PAGE_MAX), default=8192)
    command = commands.add_parser("verify", help="verify exact quotes against archived bytes")
    command.add_argument("receipt")
    args = parser.parse_args()
    try:
        return {"run": run, "pack": pack, "recall": recall, "verify": verify}[args.action](
            args, store_path(args.store))
    except (OSError, ValueError, KeyError, TypeError) as error:
        emit({"error": str(error), "verified": False})
        return 1


if __name__ == "__main__":
    sys.exit(main())
