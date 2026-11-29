# External scheduler for `ingest-live` (owner setup)

Status: in use since 29 Nov 2026 (first dispatch 14:00:49 UTC, HTTP 204, capture committed). Token expires
27 Feb 2027; rotate it before then.

## Why

GitHub's own cron for `ingest-live` (`7,37 * * * *`) has fired only about five times in 36 hours since
25 Nov. Since then a Claude scheduled task has started the capture each hour instead. That works, but
it is hourly at best and depends on Claude sessions. ADR 0003 asks for 30-minute capture until the
stopping rule is met, so a plain, reliable timer is the better fix.

An external cron service calls GitHub's `workflow_dispatch` API, which starts the same workflow you
can start by hand from the Actions tab. Nothing in the repository changes. The workflow already has
`concurrency: ingest-live`, so a dispatch that lands while a run is going simply queues behind it.

## 1. Create a narrow GitHub token

GitHub → Settings → Developer settings → Personal access tokens → **Fine-grained tokens** →
Generate new token:

- **Name:** `konis ingest dispatch`
- **Expiration:** 90 days (put a reminder in your calendar to rotate it)
- **Repository access:** *Only select repositories* → `Hefrock/konis`
- **Repository permissions:** **Actions: Read and write**. Leave everything else at *No access*.
  (Metadata: read-only is added automatically.)

What this token can do: start, re-run, cancel and delete workflow runs in this one repository.
It cannot read or change code, settings, secrets or issues. Never commit it or paste it into chat
(K9).

## 2. Create the job (cron-job.org, free)

Make an account at <https://cron-job.org>, then *Create cronjob*:

| Field | Value |
|---|---|
| Title | konis ingest-live |
| URL | `https://api.github.com/repos/Hefrock/konis/actions/workflows/ingest_live.yml/dispatches` |
| Schedule | Custom: minutes `7,37`, every hour (matches ADR 0003) |
| Request method (Advanced) | `POST` |
| Headers | `Authorization: Bearer <your token>` |
|  | `Accept: application/vnd.github+json` |
|  | `X-GitHub-Api-Version: 2022-11-28` |
|  | `Content-Type: application/json` |
|  | `User-Agent: konis-dispatch (github.com/Hefrock/konis)` |
| Request body | `{"ref":"main"}` |
| Notifications | On failure (so you hear if the token expires) |

Any other cron service that can send a POST with headers works the same way.

## 3. Test it

Use *Test run* in cron-job.org. Expect **HTTP 204** (no body). Within a minute a new `ingest-live`
run appears in the Actions tab with event `workflow_dispatch`. Common errors:
- **401**: the token is wrong or expired.
- **403**: the token lacks *Actions: write*.
- **404**: the URL is wrong or the token isn't scoped to the repo.
- **422**: the body or ref is wrong.

The same test from a terminal (replace the token placeholder):

```bash
curl -i -X POST -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" -H "X-GitHub-Api-Version: 2022-11-28" https://api.github.com/repos/Hefrock/konis/actions/workflows/ingest_live.yml/dispatches -d '{"ref":"main"}'
```

## 4. Then

- Tell Claude it works; the hourly Claude scheduled task ("konis capture backup (fresh session)")
  gets deleted, and CLAUDE.md's Operations section is updated.
- Keep GitHub's own `schedule:` in the workflow. It costs nothing and still fires sometimes.
- The `watchdog` workflow still alerts if captures stop, for example after the token expires.
- When ADR 0003's stopping rule is met, pause or delete the cron-job.org job and revoke the token.
