---
name: china-global-research
description: Conduct read-only, cross-region research across the international public web and Chinese-language sources, including Zhihu and Xiaohongshu/RedNote when accessible. Use for 中外对照搜索、国内外舆情或趋势比较、中文平台调研、知乎/小红书研究、bilingual research, cross-market validation, or requests to combine Chinese and overseas perspectives while clearly reporting access and coverage gaps.
---

# China + Global Research

Build an evidence-backed view of a topic from both Chinese-language platforms and the international public web. Treat platform access and network reach as observable constraints; never claim this skill changes the user's network route or bypasses regional restrictions.

## Core rules

- Remain read-only by default. Search, open, and summarize; do not publish, comment, like, follow, message, delete, or change an account.
- Never request or expose cookies, session tokens, passwords, or proxy credentials. Let supported browser or connector flows preserve authentication.
- Report what was actually searched, what could not be reached, and which fallback was used.
- Distinguish original sources from reposts, search snippets, mirrors, cached pages, and commentary.
- Prefer primary sources and direct platform pages. Corroborate important claims across independent sources.
- Follow applicable laws, site terms, robots rules, rate limits, and user authorization.

## Workflow

### 1. Frame the research

Infer a sensible scope from the request. Ask only when geography, time window, or decision context would materially change the result. Otherwise default to:

- regions: mainland-China signals plus outside-mainland signals
- languages: Simplified Chinese and English
- time: current information, with an explicit cutoff
- mode: read-only

Identify claims that require current verification and browse for them.

### 2. Build bilingual query packs

Create compact Chinese and English query sets before searching:

- preserve product names, people, acronyms, and quoted phrases
- add common Chinese translations, aliases, former names, and pinyin only when useful
- include problem-language, comparison-language, and skepticism-language
- add platform-specific forms such as `site:zhihu.com`, `site:xiaohongshu.com`, subreddit names, hashtags, or app-store categories

Do not translate a culturally specific term into a misleading near-equivalent. Search the original term too.

### 3. Route each source

Read [source-routing.md](references/source-routing.md) when selecting tools or handling access failures.

Use this priority:

1. Purpose-built, authorized read-only connector or API.
2. Public web search for broad discovery and externally accessible pages.
3. An authorized logged-in browser tool for sites that require the user's signed-in state.
4. A general browser tool for public pages or local services that need no login.
5. Search snippets, reputable mirrors, RSS, or secondary reporting as a labeled fallback.

For Xiaohongshu, prefer a locally run or explicitly trusted read-only MCP when available. Allow only search, feed/detail, comment-reading, profile-reading, hot-list, and transcript tools. Treat any write-capable tools as out of scope.

For Zhihu, prefer direct public pages or an authorized logged-in browser tool. Do not rely on a third-party MCP unless it is explicitly available, trusted, and restricted to read-only operations.

### 4. Search both lanes

Cover at least one useful source in each lane when available:

- China lane: Chinese public web plus relevant Chinese platforms.
- Global lane: international public web plus relevant communities, publications, product sources, or primary documents.

Search the lanes independently so one region's framing does not determine the other's query set. Use parallel tool calls when safe and useful.

### 5. Keep an evidence ledger

For every material claim, retain:

- claim
- source title and direct URL
- platform and language
- source region or audience, when inferable
- publication date and observation date
- access path: direct, logged-in browser, connector, snippet, mirror, or secondary report
- source type: primary, independent secondary, community, or repost
- confidence and corroboration

Do not present engagement counts from different platforms as directly comparable without caveats.

### 6. Deduplicate and compare

- Collapse syndicated copies and near-identical reposts into one evidence family.
- Separate popularity from credibility.
- Separate user anecdotes from representative market evidence.
- Compare shared facts, framing differences, unmet needs, sentiment, and temporal lag.
- State whether an apparent regional difference is supported or may be an artifact of missing access.

### 7. Deliver the result

Use [report-format.md](references/report-format.md) for substantial research. For a quick lookup, answer concisely but still include:

- the cross-region takeaway
- evidence from both lanes
- direct source links
- access or coverage gaps
- the research cutoff

Never describe inaccessible sources as searched.

## Failure handling

- Authentication required: ask the user to sign in through the supported browser flow; do not collect credentials.
- CAPTCHA or anti-bot challenge: pause that route and ask the user to complete it if appropriate.
- Region or network failure: label it, try an authorized alternative source, and continue the other lane.
- No direct platform access: use search-engine discovery or independent reporting and label the evidence as indirect.
- Conflicting evidence: show the disagreement and explain source quality or timing differences instead of forcing consensus.
- Thin coverage on one side: say so prominently and avoid a balanced-sounding conclusion unsupported by the sources.

