"""Behavior tests for local observation storage and evidence verification."""
import base64
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import types
import unittest
from unittest import mock

SCRIPT = Path(__file__).with_name("sol_pi.py")
sys.path.insert(0, str(SCRIPT.parent))
import sol_pi  # noqa: E402


class ObservationsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="sol-pi-test-")
        self.root = Path(self.temp.name)
        self.store = self.root / "store"

    def tearDown(self):
        self.temp.cleanup()

    def cli(self, *args):
        proc = subprocess.run([sys.executable, str(SCRIPT), "--store", str(self.store), *args],
                              capture_output=True, timeout=10)
        return proc.returncode, json.loads(proc.stdout)

    def pack(self, raw):
        source = self.root / "source.log"
        source.write_bytes(raw)
        code, result = self.cli("pack", str(source))
        self.assertEqual(code, 0, result)
        return result

    def verify(self, receipt):
        source = self.root / "receipt.json"
        source.write_text(json.dumps(receipt))
        return self.cli("verify", str(source))

    def test_failed_process_keeps_output_exit_and_permissions(self):
        code, result = self.cli("run", "--", sys.executable, "-c",
                                "import os,sys; os.write(1,b'out\\n'); os.write(2,b'err\\n'); sys.exit(7)")
        self.assertEqual(code, 7)
        self.assertEqual(result["exit_code"], 7)
        self.assertFalse(result["preview_only"])
        folder = self.store / result["handle"]
        self.assertEqual((folder / "output.bin").read_bytes(), b"out\nerr\n")
        self.assertEqual(folder.stat().st_mode & 0o777, 0o700)
        for name in ("output.bin", "metadata.json"):
            self.assertEqual((folder / name).stat().st_mode & 0o777, 0o600)

    def test_long_binary_archive_reassembles_exactly_with_bounded_preview(self):
        raw = ("中文日志\n".encode() + bytes(range(256))) * 150
        result = self.pack(raw)
        self.assertTrue(result["preview_only"])
        self.assertEqual(result["sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(sum(p["bytes"] for p in result["previews"]), 6144)
        reconstructed, offset = b"", 0
        while True:
            code, part = self.cli("recall", result["handle"], "--offset", str(offset), "--length", "8192")
            self.assertEqual(code, 0)
            reconstructed += part["text"].encode() if part["text_exact"] else base64.b64decode(part["base64"])
            offset = part["next_offset"]
            if part["eof"]:
                break
        self.assertEqual(reconstructed, raw)

    def test_snapshot_does_not_follow_source_changes_and_handles_are_unique(self):
        first = self.pack(b"old")
        second = self.pack(b"new")
        self.assertNotEqual(first["handle"], second["handle"])
        self.assertIsNone(first["exit_code"])
        code, part = self.cli("recall", first["handle"])
        self.assertEqual(code, 0)
        self.assertEqual(part["text"], "old")

    def test_quotes_unicode_stale_hash_empty_and_invented(self):
        result = self.pack("测试开始\n故障：缺少文件\n".encode())
        receipt = {"handle": result["handle"], "sha256": result["sha256"],
                   "quotes": [{"offset": len("测试开始\n".encode()), "text": "故障：缺少文件"}]}
        code, verified = self.verify(receipt)
        self.assertEqual(code, 0)
        self.assertTrue(verified["quote_integrity_verified"])
        self.assertFalse(verified["semantic_correctness_verified"])
        self.assertFalse(verified["coverage_verified"])
        for bad in [dict(receipt, sha256="0" * 64), dict(receipt, quotes=[]),
                    dict(receipt, quotes=[{"offset": 0, "text": "all tests passed"}]),
                    dict(receipt, quotes=[{"offset": True, "text": "测"}])]:
            code, output = self.verify(bad)
            self.assertNotEqual(code, 0)
            self.assertFalse(output["verified"])

    def test_tampered_archive_and_path_traversal_fail(self):
        result = self.pack(b"original")
        (self.store / result["handle"] / "output.bin").write_bytes(b"modified")
        for handle in [result["handle"], "../source.log"]:
            code, output = self.cli("recall", handle)
            self.assertNotEqual(code, 0)
            self.assertFalse(output["verified"])

    def test_symlink_source_is_rejected(self):
        source = self.root / "data"
        source.write_bytes(b"source")
        link = self.root / "symlink"
        link.symlink_to(source)
        code, output = self.cli("pack", str(link))
        self.assertNotEqual(code, 0)
        self.assertFalse(output["verified"])

    def test_empty_output_and_eof_bounds(self):
        result = self.pack(b"")
        code, page = self.cli("recall", result["handle"])
        self.assertEqual(code, 0)
        self.assertTrue(page["eof"])
        self.assertEqual(page["bytes"], 0)
        code, output = self.cli("recall", result["handle"], "--offset", "1")
        self.assertNotEqual(code, 0)

    def test_no_implicit_shell_evaluation(self):
        sentinel = self.root / "SHOULD_NOT_EXIST"
        literal = "$(touch %s)" % sentinel
        code, output = self.cli("run", "--", sys.executable, "-c", "import sys; print(sys.argv[1])", literal)
        self.assertEqual(code, 0)
        self.assertEqual(output["previews"][0]["text"], literal + "\n")
        self.assertFalse(sentinel.exists())

    def test_timeout_kills_descendants_and_preserves_early_output(self):
        sentinel = self.root / "SHOULD_NOT_EXIST"
        child = "import time,pathlib; time.sleep(2); pathlib.Path(%r).touch()" % str(sentinel)
        command = "import subprocess,sys,time; print('started',flush=True); subprocess.Popen([sys.executable,'-c',%r]); time.sleep(30)" % child
        code, output = self.cli("run", "--timeout", "1", "--", sys.executable, "-c", command)
        self.assertEqual(code, 124)
        self.assertEqual(output["state"], "timed_out")
        self.assertIn("started", output["previews"][0]["text"])
        time.sleep(1.2)
        self.assertFalse(sentinel.exists())

    def test_interruption_is_non_success(self):
        ready = self.root / "ready"
        command = "import pathlib,time; pathlib.Path(%r).touch(); print('started',flush=True); time.sleep(30)" % str(ready)
        process = subprocess.Popen([sys.executable, str(SCRIPT), "--store", str(self.store),
                                    "run", "--", sys.executable, "-c", command],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            deadline = time.monotonic() + 5
            while not ready.exists() and time.monotonic() < deadline:
                time.sleep(0.02)
            self.assertTrue(ready.exists())
            process.send_signal(signal.SIGTERM)
            stdout, stderr = process.communicate(timeout=5)
            output = json.loads(stdout)
            self.assertEqual(process.returncode, 143, stderr)
            self.assertEqual(output["exit_code"], 143)
            self.assertEqual(output["state"], "interrupted")
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()

    def test_missing_executable_is_non_success(self):
        code, output = self.cli("run", "--", str(self.root / "absent"))
        self.assertEqual(code, 127)
        self.assertEqual(output["state"], "launch_failed")

    def test_failed_pack_and_seal_leave_no_partial_archive(self):
        code, output = self.cli("pack", str(self.root / "does-not-exist.log"))
        self.assertNotEqual(code, 0)
        self.assertFalse(output["verified"])
        self.assertEqual(list(self.store.iterdir()), [])

        run_args = types.SimpleNamespace(timeout=5, command=[sys.executable, "-c", "print('hi')"])
        with mock.patch.object(sol_pi, "seal", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                sol_pi.run(run_args, self.store)
        self.assertEqual(list(self.store.iterdir()), [])

    def test_verify_multiple_quotes_with_single_open_and_late_mismatch(self):
        result = self.pack(b"alpha\nbeta\ngamma\n")
        good = {"handle": result["handle"], "sha256": result["sha256"],
                "quotes": [{"offset": 0, "text": "alpha"}, {"offset": 6, "text": "beta"}, {"offset": 11, "text": "gamma"}]}
        code, verified = self.verify(good)
        self.assertEqual(code, 0)
        self.assertEqual(verified["quotes_verified"], 3)

        bad = dict(good, quotes=[{"offset": 0, "text": "alpha"}, {"offset": 11, "text": "WRONG"}])
        code, output = self.verify(bad)
        self.assertNotEqual(code, 0)
        self.assertFalse(output["verified"])

        huge = dict(good, quotes=[{"offset": 2**64, "text": "alpha"}])
        code, output = self.verify(huge)
        self.assertNotEqual(code, 0)
        self.assertFalse(output["verified"])

    def test_stop_tolerates_permission_error(self):
        emitted = []
        fake_proc = types.SimpleNamespace(pid=999999, poll=lambda: None, wait=lambda timeout=None: 0)
        def popen_then_signal(*_args, **_kwargs):
            os.kill(os.getpid(), signal.SIGINT)
            return fake_proc
        with mock.patch.object(sol_pi, "emit", side_effect=emitted.append), \
             mock.patch.object(sol_pi.subprocess, "Popen", side_effect=popen_then_signal), \
             mock.patch.object(sol_pi.os, "killpg", side_effect=PermissionError("EPERM")) as kill_mock:
            code = sol_pi.run(types.SimpleNamespace(timeout=5, command=["echo", "ok"]), self.store)
        self.assertEqual(code, 128 + signal.SIGINT)
        self.assertEqual(kill_mock.call_count, 2)
        self.assertEqual(emitted[-1]["state"], "interrupted")

    def test_timeout_kill_failed_when_post_kill_wait_times_out(self):
        emitted = []
        fake_proc = types.SimpleNamespace(
            pid=999999,
            poll=lambda: None,
            wait=mock.Mock(side_effect=subprocess.TimeoutExpired(["sleep"], 5)),
        )
        with mock.patch.object(sol_pi, "emit", side_effect=emitted.append), \
             mock.patch.object(sol_pi.subprocess, "Popen", return_value=fake_proc), \
             mock.patch.object(sol_pi.os, "killpg", side_effect=PermissionError("EPERM")):
            code = sol_pi.run(types.SimpleNamespace(timeout=1, command=["sleep", "10"]), self.store)
        self.assertEqual(code, 124)
        self.assertEqual(emitted[-1]["state"], "kill_failed")
        self.assertEqual([call.kwargs.get("timeout") for call in fake_proc.wait.call_args_list], [1, 5, 5])

    def test_stop_skips_killpg_when_process_already_exited(self):
        emitted = []
        fake_proc = types.SimpleNamespace(pid=999999, poll=lambda: 0, wait=lambda timeout=None: 0)
        def popen_then_signal(*_args, **_kwargs):
            os.kill(os.getpid(), signal.SIGINT)
            return fake_proc
        with mock.patch.object(sol_pi, "emit", side_effect=emitted.append), \
             mock.patch.object(sol_pi.subprocess, "Popen", side_effect=popen_then_signal), \
             mock.patch.object(sol_pi.os, "killpg") as kill_mock:
            code = sol_pi.run(types.SimpleNamespace(timeout=5, command=["echo", "ok"]), self.store)
        self.assertEqual(code, 128 + signal.SIGINT)
        self.assertEqual(kill_mock.call_count, 0)
        self.assertEqual(emitted[-1]["state"], "interrupted")


if __name__ == "__main__":
    unittest.main()
