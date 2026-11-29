# ADR 0017: 90-day backstop for the capture stopping rule

Status: proposed (29 Nov 2026). Takes effect when the owner accepts it. It amends ADR 0003
going forward only (K8).

## Context

ADR 0003 keeps 30-minute capture until all three of these hold:
1. a dry spell at KBRL;
2. then a wind gust above 6.7 m/s;
3. then EPA or the Army publish post-event soil and air laboratory results.

After that, capture drops to daily through spring thaw.

Condition 3 depends on agencies that have given no publication date. If results are never
posted, or are posted somewhere konis does not watch, the rule never fires and 30-minute capture
runs indefinitely. Meanwhile most captures already find nothing new. On 28-29 Nov, about 85% of
fetches were `unchanged`. The EPA Xact layer has had no new readings since
27 Nov 13:21 UTC.

## Decision

Add a time backstop to ADR 0003. Everything else in ADR 0003 is unchanged.

- **Backstop date: 23 Feb 2027 15:00 UTC.** That is 90 days after T0 (25 Nov 2026 15:00:32 UTC,
  ADR 0013). If the ADR 0003 conditions have not all been met by then, capture drops to daily
  anyway, exactly as if they had been met.
- **Daily phase.** Daily capture runs through spring thaw, which ends on **30 Apr 2027** for
  this rule. On that date scheduled capture stops, whichever path led into the daily phase.
- **Re-escalation.** During the daily phase, 30-minute capture resumes for 14 days if:
  - EPA or the Army publish post-event laboratory results;
  - EPA Xact readings resume; or
  - an agency announces new sampling, a new detonation or a new advisory for the site.

  The trigger is noted in `docs/PROGRESS.md`.
- **Wind-down at the final stop:**
  - pause the cron-job.org job and revoke its token;
  - leave GitHub's `schedule:` disabled or removed;
  - publish a final `data-YYYY-MM-DD` release and verify it with `konis verify`;
  - state in the README that the archive is closed and dated.
- **No analysis effect.** This changes when the archive is updated, not any analysis
  definition. ADR 0012 Part B episodes are evaluated whenever data exist, at any capture rate.

## Why 90 days and 30 April

- Ninety days gives EPA and Army laboratory results a full quarter to appear, which is typical
  of post-response sampling reports. It also covers the period in which the lead NAAQS uses a
  rolling 3-month average (K10), so any official air-filter results would fall inside the
  archived window.
- 30 April is a practical end to freeze-thaw and spring wind in south-east Iowa. It is chosen
  in advance, not estimated from data.

## Consequences

- The archive has a known maximum end date.
- 30-minute capture lasts at most about 3 months, then daily capture runs until 30 Apr 2027.
- Anything published after the final stop is not captured unless the owner reopens the archive
  with a new ADR.
