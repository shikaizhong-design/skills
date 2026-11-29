# Source routing

Use the narrowest authorized route that can answer the question.

| Need | Preferred route | Fallback | Required disclosure |
|---|---|---|---|
| Broad current web discovery | Web search | General browser tool | Search cutoff and query scope |
| Official facts or documentation | Original publisher or primary document | Reputable secondary reporting | Whether the source is primary |
| Zhihu public answers | Direct page or public web search | Authorized logged-in browser tool; then labeled snippets | Login or indirect-access status |
| Xiaohongshu notes | Trusted local read-only MCP or an authorized logged-in browser tool | Public search snippets or independent reporting | Login, connector, or indirect path |
| Chinese news and business sources | Direct Chinese publisher pages | RSS, archive, or reputable aggregator | Mirror or aggregator use |
| Overseas communities | Direct public pages or web search | Reputable reporting quoting the discussion | Whether community content was sampled |
| A page already open for the user | An authorized logged-in browser tool | General browser tool only if authentication is unnecessary | Which browser context was used |

## Connector discovery

When a relevant connector is not already callable, search the available tools for the exact read-only capability. Do not install, download, or start an unknown third-party service merely because it appears in a repository or registry. Explain the option and obtain user authorization before adding software or granting account access.

For a Xiaohongshu connector, allow capabilities equivalent to:

- search notes or feeds
- list recommendations or hot topics
- read note details
- read comments and replies
- read public profiles
- retrieve transcripts

Do not call capabilities equivalent to:

- publish or schedule
- comment or reply
- like, favorite, follow, or message
- change account configuration
- remove content or accounts

## Access-path labels

Use one of these labels in notes or the final report:

- `direct-public`
- `logged-in-browser`
- `authorized-connector`
- `search-snippet`
- `mirror-or-cache`
- `secondary-report`

These labels describe evidence quality and reproducibility; they are not claims about the user's physical location.

## Coverage checks

Before synthesis, confirm:

- at least one China-lane source was actually accessed, or the gap is explicit
- at least one global-lane source was actually accessed, or the gap is explicit
- major claims have a direct link
- time-sensitive figures have dates
- reposts are not counted as independent corroboration
- platform engagement metrics are not compared without normalization caveats

