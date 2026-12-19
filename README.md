# Experimental scanner uptime monitor

This public repo contains no application code, credentials or secrets.
It only checks the public readiness endpoint of the private experimental
SIGNAL AI PRO scanner on Render.

## Check

- Schedule: every 5 minutes (`*/5 * * * *`, UTC; GitHub may delay a run at busy times).
- URL: `SCANNER_BASE_URL` + `/health/ready`.
- Pass: HTTP 200, `status` is `LIVE`, `ready` is true, and both the scheduler
  and heartbeat tasks are running.
- Fail: any other HTTP status, invalid JSON, non-LIVE status, timeout, or missing
  scheduler/heartbeat task.

A failed run sends GitHub Actions failure email notifications. The scanner
heartbeat and Render health check (`/health`) remain active separately.

## Setup after the Render service exists

1. In this repo: **Settings > Secrets and variables > Actions > Variables**.
2. Add a repository variable named `SCANNER_BASE_URL` with the Render base URL,
   for example `https://signal-ai-pro-experimental.onrender.com` (use the real
   URL from Render).
3. Do not add a token. The readiness endpoint is public and needs no secret.
4. In GitHub **Settings > Notifications**, enable email notifications for
   failed workflows.
5. Run the workflow manually once with **Actions > Experimental scanner uptime
   check > Run workflow** to confirm it passes.

## Limits

GitHub scheduled workflows can be delayed. Use the scanner SQLite heartbeat
records as the primary uptime evidence for the 24-hour test.
