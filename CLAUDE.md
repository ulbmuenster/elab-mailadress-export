# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this does

Single-file CLI (`get_mails.py`) that queries the ElabFTW API and exports email addresses for mailing lists. Targets two ElabFTW instances: staging (`elab-staging.uni-muenster.de`) and production (`elab.uni-muenster.de`). Output lands in `output/`.

Two export modes:
- All active users (users with at least one login)
- Team leaders only (usergroup == 2 in any team)

Two output formats:
- Newline-separated `.txt` for Mailman import
- Semicolon-separated `.txt` for Outlook

## Running

Prefer `uv` (per global rules), but the project ships with Pipenv and Docker:

```bash
# uv
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
python get_mails.py

# Pipenv
pipenv install && pipenv run python get_mails.py

# Docker
docker compose run mailscript
```

Script prompts interactively for: environment (staging/prod), API key, user scope, output format.

API key generated at: `https://elab.uni-muenster.de/ucp.php?tab=4`

## Architecture

All logic lives in `get_mails.py`:

- `ElabFTW` class — wraps `requests.Session`, handles auth via `Authorization` header, exposes `get_all_users`, `get_active_users`, `get_active_team_leaders`
- `connect_to_elabftw()` — instantiates and validates connection, loads `all_users`
- `save_to_textfile()` / `save_for_outlook()` — write deduplicated email sets to `output/`
- `start()` — Click entry point, interactive prompts orchestrate everything

Active users = users where `last_login` is non-null. Team leaders = usergroup 2 (requires individual `/api/v2/users/{id}` call per user to get team membership).
