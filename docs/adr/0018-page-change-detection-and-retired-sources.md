# ADR 0018: Page change detection by visible text; retired sources

Status: accepted (29 Nov 2026, owner request). It applies to captures from its merge onward.
Nothing already in `data/raw/` is changed or removed (K1).

## Context

On 28-29 Nov konis stored many "new" versions of web pages whose content had not changed.
Comparing each source's stored versions by visible text and links:

| Source | Versions stored | Distinct by text and links |
|---|---|---|
| `iepa_updates` | 39 | 1 |
| `iowa_hhs_lead` | 13 | 1 |
| `epa_news_initial_air` | 7 | 1 |
| `iowa_hsemd_resources` | 2 | 1 |

The differences came from:
- Illinois EPA: a build timestamp inside embedded JSON;
- Iowa HHS: per-request script nonces, generated element ids and a New Relic script;
- EPA: cache-busting `?xxxx` suffixes on stylesheet URLs.

The earlier byte-level normalizer missed these patterns. The noise grows the repository, and it
blurs the claim that each stored version is a real change.

Separately, `army_article_297039` has returned HTTP 404 on every fetch since 28 Nov 19:02 UTC
(Issue #14). Its last successful capture was 28 Nov 17:45 UTC.

## Decision

1. **Page fingerprint.** For `page` sources, a change means a change in either of these:
   - the page's visible text, with whitespace collapsed and script, style, noscript, template
     and svg content ignored;
   - the set of link targets (`a href`, `iframe src`), with known volatile query parameters
     normalized.

   This is `engine.page_fingerprint`. It keeps a link that is added or removed, such as a new
   results PDF, as a change, because the linked-document harvester (ADR 0008) depends on links.
   - **Unchanged:** when the fingerprint changes, the full original bytes are still stored with
     their sha256 (K1).
   - **Unchanged:** files, ArcGIS layers and JSON sources keep their existing change detection.
   - **Fallback:** if the HTML cannot be parsed, the previous byte-level normalization is used.
2. **One-off effect.** The first capture after this change sees a new fingerprint for every
   page source, so each page is stored once more. After that, only real changes are stored.
3. **Retired sources.** `Source.retired` holds a dated reason. Retired sources are not fetched
   and do not appear in capture logs; their archived copies remain. `army_article_297039` is
   retired. If the Army restores the page, un-retire it in a new commit that cites this ADR.

## Consequences

- Each stored page version reflects a change a reader could see: text or links.
- The trade-off: changes only in metadata, such as an `og:updated_time` meta tag, styling or
  scripts, are not stored. They are not content.
- Issue #14 is closed. It cannot close automatically, because the alert rule needs two
  successful runs and a retired source has no runs.

## Note (1 Dec 2026): skipped site-wide blocks

army.mil article pages carry a rotating "TOP STORIES" sidebar (`<div class="top-stories">`) of
unrelated Army news. It caused 2-8 new copies a day of unchanged articles. The fingerprint
now also skips blocks whose class is in `_TextLinks.SKIP_CLASSES` (currently `top-stories`).
Against the real captures, each of the four watched Army articles collapses to a single distinct
version, and the article text and captions are kept. The first run after the change stores each
Army article once more.
