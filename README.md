# Vault

A personal password vault that runs entirely in the browser. Everything is encrypted on your device before it is stored. There is no server and no account with this app. The optional sync stores only the encrypted file, in a hidden folder of your own Google Drive.

Live: https://vincemaquilang.github.io/password-vault/

- **Encryption:** AES-GCM-256. The key comes from your master password via PBKDF2-SHA256 with 600,000 iterations. The master password is never stored or sent anywhere.
- **Several vaults:** each vault has its own name, its own master password and its own logins. You might keep one for you and one for a partner.
- **Sync:** each vault can sync with a different Google account, through Google Drive's app data folder.
- **Installable:** it works as a home-screen app on Android and iPhone.
- **Single file:** the whole app is `index.html`. There is no build step and nothing to install.

> **There is no password reset.** If you forget a vault's master password, nobody can recover that vault. Write the password down and keep it somewhere safe.

---

## Part 1: Using it

### Create your first vault
1. Open the live link above.
2. Enter a vault name, for example *My vault*, and choose a master password of at least 12 characters.
3. Tap **Create vault**.

### Add logins
- **+ New** opens a list of common services: banks, e-wallets, email, social media, government sites and more. Pick one, then fill in the username and password.
- **Generate** creates strong random passwords.
- Entries that use weak or reused passwords are marked so you can change them.

### Pin it to your phone's home screen
1. Open the link in **Chrome** on Android or **Safari** on iPhone.
2. Add it to your home screen:
   - **Android:** ⋮ menu → **Install app** or **Add to Home screen**.
   - **iPhone:** **Share** → **Add to Home Screen**.
3. It shows up as **Vault** with a blue padlock icon and opens full-screen.

If you pinned it before the icon existed and it shows a letter instead, remove the shortcut, refresh the page and pin it again.

### More than one vault (for example, your partner's)
1. Tap **Settings → + New vault**. You can also tap **+ New vault** on the unlock screen.
2. Give it a name and **its own master password**.
3. To switch vaults, tap **Lock** and pick a vault from the **Vault** dropdown.

Each vault opens only with its own master password.

### Sync between phone and PC (Google Drive)
Do this once in each vault:

1. Unlock the vault.
2. Go to **Settings → Google Drive sync → Connect Google Drive**.
3. **Pick the Google account** this vault should sync with. Each vault can use a different account. For example, your vault can use your Gmail and your partner's vault can use theirs.

On another phone or PC:

1. Open the site.
2. On the **Create your vault** screen, tap **Get it from Google Drive**.
3. Choose the same Google account.
4. Pick the vault and enter its master password.

To add another vault to a device that already has one, tap **+ New vault**, then **Get it from Google Drive**.

How sync behaves:
- Changes sync automatically while the app is open. The button at the top shows **✓ Synced**.
- Google sign-in lasts about an hour. After that the button shows **Sync paused · tap**: tap it to continue.
- If the master password was changed on another device, the app asks for it once and then uses it everywhere.

### Share a vault with someone else's Google account
1. Unlock the vault and connect Google Drive sync.
2. Go to **Settings → Share this vault**, type their Gmail and tap **Share**. Google emails them an invite.
3. Tell them the vault's **master password** separately. The email doesn't include it.
4. On their phone or PC they tap **Open a vault shared with me**, sign in with **their own** Google account, pick the vault and enter the master password.
   - If the vault isn't in their list, tap **Copy link to the vault file** in the share section and send them the link. Opening it once puts the file in their "Shared with me". Google sometimes holds back newly shared files or puts them in Spam.
5. Edits sync to everyone. To stop sharing, tap **Remove** next to their name. Their syncing stops at once, but their device keeps the copy it already has. Change the master password to lock them out of that copy too.

Their Gmail must also be a test user in Google Cloud (see Part 2, step 2).

### Backups
**Settings → Download backup** saves an encrypted file of the vault you have open. To bring it back, use **Restore backup…**, or **Restore from a backup file** on a new device. You need that vault's master password to open the file.

---

## Part 2: Setting up your own copy (hosting + Google sign-in)

You only need this to run your own copy, or to let a new Google account use sync.

### 1. Host it on GitHub Pages
1. Fork or copy this repository to your GitHub account. It must be **public** to use free GitHub Pages.
2. Go to **Settings → Pages → Build and deployment**. Set **Source** to *Deploy from a branch*, **Branch** to `main`, and the folder to `/ (root)`.
3. Wait a minute. The site will be at `https://<your-username>.github.io/<repo-name>/`.

The repository holds only the app's code. Your logins are never stored in it.

### 2. Create the Google sign-in (OAuth client) for Drive sync
1. Go to https://console.cloud.google.com/ and **create a project**, for example *password-vault*.
2. Open **APIs & Services → Library**, search for **Google Drive API** and click **Enable**.
3. Open **Google Auth Platform**, also called *OAuth consent screen*, and set it up:
   - **App name:** Vault. **Support email:** your Gmail.
   - **Audience:** **External**.
   - **Contact email:** your Gmail. Accept the user data policy and click **Create**.
4. **Data access → Add or remove scopes.** Add `https://www.googleapis.com/auth/drive.appdata` and `https://www.googleapis.com/auth/drive.file`, then **Save**.
   - `drive.appdata` lets the app use its own hidden folder.
   - `drive.file` lets it use only files it created or that someone picked in Google's file picker. It's needed for sharing.
   - Neither lets the app see your other Drive files.
5. **Audience → Test users → + Add users.** Add **every Gmail address that will use sync**, for example yours and your partner's.
   - While the app is in *Testing* mode, only these accounts can sign in. Anyone else sees "access blocked".
   - You can add up to 100 test users.
6. **Clients → + Create client:**
   - **Application type:** *Web application*.
   - **Authorized JavaScript origins:** add your site's origin, for example `https://<your-username>.github.io`. Use the origin only, with no path. For local testing, also add `http://localhost:8765`.
   - Leave **Authorized redirect URIs** empty.
   - Click **Create** and copy the **Client ID**. It ends in `.apps.googleusercontent.com`.

### 3. For sharing: Google Picker
1. **APIs & Services → Library**: enable **Google Picker API**.
2. **APIs & Services → Credentials → Create credentials → API key**:
   - Under **API restrictions**, allow only **Google Picker API**.
   - Under **Application restrictions**, choose **Websites** and add `https://<your-username>.github.io/*`. Use the site without the repo path: browsers send Google only the site part, so a pattern with the path makes the Picker say "The API developer key is invalid".
3. Put the key and your **project number** in `index.html`. The project number is the first part of the Client ID.

   ```js
   const PICKER_API_KEY = 'AIza...';
   const GOOGLE_APP_ID = '123456789012';
   ```

This key only works from your site and only for the Picker, so it's safe in a public repo.

### 4. Put the Client ID in the app
In `index.html`, find this line and paste your Client ID:

```js
const GOOGLE_CLIENT_ID = 'xxxxxxxx.apps.googleusercontent.com';
```

The Client ID is not a secret, so it is safe in a public repository. Commit and push. GitHub Pages updates within a minute or two.

If `GOOGLE_CLIENT_ID` is left empty, the app works without sync: the Google Drive options are simply hidden.

### Letting another person use sync later
Add their Gmail under **Google Auth Platform → Audience → Test users**. Nothing in the code needs to change.

---

## Running it locally

```powershell
python -m http.server 8765 --directory .
```

Open http://localhost:8765. It must be served over `http://localhost` or `https://`, because browsers block the encryption API on `file://` pages.

## Regenerating the icons

```powershell
pip install pillow
python tools/make_icons.py
```

This writes `icon.svg`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` and `apple-touch-icon.png`.

## How the data is stored

| Where | What |
|---|---|
| Browser `localStorage` | Each vault, encrypted. The first vault is `personal-vault.v1`; others are `personal-vault.v1.<id>`. Plus the list of vault names and each vault's sync status. |
| Google Drive (hidden app folder) | One encrypted file per vault: `vault.json` for the first, `vault-<id>.json` for the others. The vault's name is kept as a file property. |
| Memory only | The unlocked vault and the Google sign-in token. Both are cleared when the vault locks or the page closes. |

Logos are loaded from Google's favicon service, which sees website names but never usernames or passwords. You can turn this off in **Settings**.
