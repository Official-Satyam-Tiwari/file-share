# PhoneBeam

Send files, photos and text between a computer and a phone (iPhone, Android, Windows, Mac), end-to-end encrypted, straight from the browser. No app, no upload, no account, no backend of its own.

Live: https://official-satyam-tiwari.github.io/phonebeam/

## Layout
```
app/                 the whole web app, a static folder (this is what gets deployed)
  index.html         page, styles and all app code (no build step)
  sw.js              service worker: offline shell + Android share-sheet target
  manifest.webmanifest, icon-*.png, apple-touch-icon.png
tools/make_icons.py  regenerates the icons and og-phonebeam.png (needs Pillow)
scripts/serve.ps1    local server at http://127.0.0.1:8765/
scripts/deploy.ps1   copies app/ into ../My_Website/phonebeam/
og-phonebeam.png     social preview image (lives in the site's assets/img/)
python/              `pip install phonebeam`: terminal client (same protocol, via the relay)
STORE.md             Microsoft Store + PyPI publishing guide
LAUNCH.md            launch posts
```

## Develop
```powershell
.\scripts\serve.ps1
```
Open http://127.0.0.1:8765/ in one tab, click **Open a beam**, and open the link in another tab.
- Add `?relay` before the `#` in the joining link to force the backup relay.
- Web Crypto needs `localhost` or HTTPS, so opening the file directly from disk won't work.

## Deploy to the website
```powershell
.\scripts\deploy.ps1
```
Then commit and push from `My_Website`. `/beam/` on the site is a small redirect to `/phonebeam/`. If you change `sw.js` or the cached CDN files, bump `SHELL` (`phonebeam-v1` → `v2`) so installed apps update.

## How it works
- **Key:** the device that opens a beam makes a random 256-bit AES-GCM key. The key goes in the link's `#fragment` (and the QR code), which browsers never send to any server. The joining page removes it from the address bar.
- **Encryption:** every message (file info, each chunk, each text) is AES-GCM encrypted with a fresh IV. The authenticated data covers the direction (host/guest) and a per-connection counter, so a server in between can't read, alter, drop, replay, reorder or reflect anything.
- **Transport:**
  - **Direct:** WebRTC data channel, peer to peer. The devices find each other through the free PeerJS cloud signalling server, using Google and Cloudflare STUN.
  - **Backup relay:** if no direct path forms within 12 s (strict NAT, phone on mobile data), traffic goes through Piping Server (`ppng.io`), a free HTTP relay that stores nothing. Relay paths come from a hash of the key. It's slow (~20 KB/s): fine for photos and documents.
  - **Optional TURN:** put a Metered TURN credentials URL in `TURN_CREDENTIALS_URL` in `app/index.html` (free tier at metered.ca) to get fast relayed connections.
- **Rooms:** the host is the hub. Any number of guests can join, and files and text from the host go to all of them. Each link has its own counters and queue.
- **Resume:** each file has an id. After a reconnect, both sides send a hello listing partial files, and the sender continues from the byte where the receiver stopped. Guests reconnect on their own.
- **Emoji check:** four emoji from a hash of the key. Matching emoji on every screen mean everyone holds the same key.

## Features
- QR pairing, with a built-in scanner (BarcodeDetector, or jsQR on iPhone) or the phone's camera app
- Previews for images, video, audio, PDF and text/code, plus thumbnails
- Text, links and passwords, with Copy buttons
- Paste files with Ctrl+V
- Share / Save to Photos on phones
- Save everything received as a ZIP (store-only ZIP writer, no library)
- Speed and time left, screen kept awake during transfers, warning before closing mid-transfer, vibration and tab alert when something arrives
- Installable PWA: offline shell, and on Android "Share → PhoneBeam" from any app

## Limits and ideas
- Guests send to the host only; the host doesn't forward guest files to other guests.
- Received files are held in memory, so multi-GB files depend on the receiving device's RAM.
- Ideas: forward guest files to the whole room, stream large files to disk (File System Access API), add SRI hashes or vendor the CDN scripts.
