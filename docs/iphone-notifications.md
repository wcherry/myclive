# Turning on iPhone notifications

Notifications need two things: an Apple push key (APNs) on the server, and the app on your phone with notifications allowed.

## 1. Create the APNs key (one time)

1. Go to developer.apple.com → Certificates, Identifiers & Profiles → **Keys** → **+**.
2. Give it a name and tick **Apple Push Notifications service (APNs)**. Continue, then Register.
3. **Download the `.p8` file.** Apple lets you download it only once.
4. Note the **Key ID** (10 characters, also in the file name `AuthKey_<KeyID>.p8`) and your **Team ID** (the `DEVELOPMENT_TEAM` in `ios/project.yml`).

## 2. Give the key to the server

### Running on the Mac (`cargo run -- serve`)

Put the file somewhere outside the repo, for example `~/.clive/AuthKey_ABCDE12345.p8`. Then add to `.env`:

```sh
APNS_KEY_FILE=/Users/<you>/.clive/AuthKey_ABCDE12345.p8
APNS_KEY_ID=ABCDE12345
APNS_TEAM_ID=<your team id>
```

### Running in Docker on the home server

1. Create an `apns/` folder next to `compose.yaml` and put the file in it.
2. The container runs as user 10001, so give it the file:
   ```sh
   sudo chown 10001 apns/*.p8 && sudo chmod 400 apns/*.p8
   ```
3. Add to `.env`:
   ```sh
   APNS_KEY_FILE=/app/apns/AuthKey_ABCDE12345.p8
   APNS_KEY_ID=ABCDE12345
   APNS_TEAM_ID=<your team id>
   ```

### Check it

Restart Clive (`docker compose up -d` in Docker). The log should say **`push notifications on`**.

If it says `push notifications off (no APNs key configured)`, a variable is missing or the path is wrong.

## 3. On the iPhone

1. Install the app from Xcode:
   ```sh
   cd ios && xcodegen generate && open Clive.xcodeproj
   ```
   Then plug in the phone and press Run.
2. Connect it as yourself. Sign in to the dashboard with your own account (not `admin`), go to **API tokens**, create one, and scan the QR code with the iPhone Camera app.
3. Allow notifications when the app asks. Its **Settings** screen should show **Notifications: On** and **Signed in as** your name.

## Notes

- Notifications go only to the phones of the job's owner. A phone registered with your token gets only your notifications.
- If Settings says **"Allowed, not registered"**, the server rejected the phone's registration. The usual cause is a token that isn't tied to your account.
- Builds run from Xcode use Apple's test (sandbox) push servers, and the app tells the server this automatically. TestFlight and App Store builds use the production servers.
- Revoking the app's token on the dashboard stops its notifications.
- To keep answer text out of Apple's servers, set `include_text = false` under `[push]` in `clive.toml`. Notifications then say only "Done: <your question>" and "Allow <tool>?".
