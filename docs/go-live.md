# Go-live checklist

Work through this once on the home server before the household starts relying on Clive. Each step says how to check it. Commands assume Docker Compose in the folder with `compose.yaml`; inside the container the CLI is `docker compose exec clive clive …`.

## 1. Secrets and config

- [ ] `.env` is filled in from `.env.example`: `ANTHROPIC_API_KEY`, `WEB_PASSWORD` (12+ characters), `SECRET_KEY` (`openssl rand -base64 32`) and `TZ`, the same zone as Home Assistant.
- [ ] **`SECRET_KEY` is saved somewhere other than the server**, such as a password manager. Every stored Neutrino token and email password is encrypted with it, and a database restored without it has unreadable credentials.
- [ ] `PUBLIC_URL` is set to the address people use (for example `https://clive.<tailnet>.ts.net`) if you'll make invite or reset links from the CLI. The dashboard builds its links from the address it was reached at, so this only matters for the CLI.
- [ ] `clive.toml` is copied from `clive.example.toml`. Check the result with `docker compose exec clive clive config`: the policy, `[push]` and `[rules]` sections should say what you expect.

## 2. A spending limit

The built-in budget cap comes after go-live ([#4](https://github.com/wcherry/myclive/issues/4)). Until then:

- [ ] Set a **monthly spend limit on the Anthropic Console** (Settings → Limits) for the workspace that the API key belongs to. Watchers, schedules, check-ins and home rules start model calls on their own, and this limit is the backstop.
- [ ] Note the starting point: `docker compose exec clive clive usage`. Check it again after the first week.

## 3. Start it and check it's healthy

- [ ] `docker compose pull && docker compose up -d`
- [ ] `curl http://<server>:8080/healthz` answers `ok`.
- [ ] `docker compose logs clive` has no errors and says `push notifications on` (once the APNs key is in place, step 6).
- [ ] Whisper and Piper are running: `docker compose ps`.
- [ ] Optional: pin the image to a version tag (for example `ghcr.io/wcherry/myclive:0.6.12`) instead of `latest`, so an update happens only when you change it. Rolling back is then changing the tag back and running `docker compose up -d`.

## 4. Access

- [ ] HTTPS on the tailnet: `tailscale serve --bg http://127.0.0.1:8080`, then open `https://<server's Tailscale name>` from a phone that is off the home Wi-Fi.
- [ ] Decide whether the plain-HTTP LAN address stays open. On the LAN, passwords travel unencrypted; if everyone uses the Tailscale address, you can publish the port on `127.0.0.1` only in `compose.yaml` (`"127.0.0.1:8080:8080"`). Home Assistant then can't reach Clive at its LAN address, so only do this if Home Assistant runs on the same machine or reaches Clive over Tailscale.

## 5. Accounts

- [ ] Sign in as `admin` with `WEB_PASSWORD` and **invite each person**. Each invite link works once, for 7 days.
- [ ] Upgrading from the single-user version: `clive users rename owner <you>`, then `clive users reset <you>` for a link to set your password.
- [ ] Switch on **Home Assistant** for the people who should control the house.
- [ ] Check `clive users list`: everyone is `active`, `ha:` is right, and nobody still shows `(no web password yet)`.

## 6. Each person

Do these signed in as yourself, not as `admin`.

- [ ] **Settings:** Neutrino token (Clive checks it before saving), email accounts, home location and quiet hours.
- [ ] Email works: `clive email-check --user <name>` logs in to each account without a model call.
- [ ] **iPhone app:** create an API token on the dashboard, scan its QR code with the Camera app, and allow notifications. The app's Settings should show **Notifications: On** and the right account. Full steps: [iphone-notifications.md](iphone-notifications.md).
- [ ] **A test notification:** ask the app for a short piece of research ("research three day trips from home"). A notification should arrive when it's done.
- [ ] **A test approval:** ask for something that needs your OK (with Home Assistant on, "lock the front door"). The notification should have **Allow** and **Decline**, and Allow should ask for Face ID.
- [ ] **Siri:** "Hey Siri, ask Clive what's on my calendar tomorrow."

## 7. Home Assistant and voice

- [ ] `cargo run -p clive-ha --example ha_probe` (from a checkout with `.env`), or ask Clive "what lights are on?", reads the house.
- [ ] Ask Clive to make a home rule ("tell me when the washing machine finishes") and see it under **Activity → Home rules**.
- [ ] Home Assistant Assist uses Clive as its conversation agent, with **Prefer handling commands locally** on: "turn off the den light" is instant, and "what's on my calendar tomorrow?" is answered by Clive.

## 8. Backups

The database is SQLite in WAL mode, so don't copy the file while Clive runs. Use SQLite's online backup instead.

- [ ] Find the data volume: `docker volume ls | grep clive-data` (Compose names it `<folder>_clive-data`).
- [ ] Back up nightly from cron. The Clive image has no `sqlite3`, so run it from a small SQLite image, for example:
  ```sh
  docker run --rm -v <folder>_clive-data:/data:ro -v /srv/backups/clive:/backup \
    keinos/sqlite3 sqlite3 /data/clive.db ".backup /backup/clive-$(date +%F).db"
  ```
  Keep a few weeks of copies, and also copy them off the server.
- [ ] Back up alongside it: `.env` (it has `SECRET_KEY`), `clive.toml` and the `apns/` key.
- [ ] **Test a restore once:** run a second Clive against a copy of the backup and the same `SECRET_KEY`, sign in, and check that a person's settings still show their Neutrino and email as connected.

## 9. After go-live

- [ ] After a week, look at `clive usage` and the Anthropic Console, and set the built-in cap from real numbers ([#4](https://github.com/wcherry/myclive/issues/4)).
- [ ] Check **Audit** for anything that ran that you didn't expect.
