# Publishing PhoneBeam: Microsoft Store (free) and PyPI

## Microsoft Store (free for individuals)

Everything the store needs is already live:
- **App URL:** https://official-satyam-tiwari.github.io/phonebeam/ (the manifest has icons, screenshots and a share target)
- **Privacy policy:** https://official-satyam-tiwari.github.io/phonebeam/privacy/
- **Screenshots:** `app/screenshots/` (1366×768 desktop, plus one phone shot)

### Steps
1. **Developer account:** go to https://storedeveloper.microsoft.com, sign in with a Microsoft account and choose **Individual**. Free; you'll verify your identity with an ID.
2. **Reserve the name:** in Partner Center → *Apps and games* → *New product* → *MSIX or PWA app*, reserve **PhoneBeam**. If it's taken, use "PhoneBeam – File Transfer".
3. **Package the app:** open https://www.pwabuilder.com, paste the App URL and click *Package for stores* → *Windows*. Copy the **Package ID, Publisher ID and Publisher display name** from Partner Center → *Product identity* into PWABuilder. Download the zip.
4. **Upload:** in Partner Center → your app → *Packages*, upload the `.msixbundle` from the zip, and keep the zip's `.classic.appxbundle` for older Windows.
5. **Store listing:** paste the text below and upload the screenshots and `og-phonebeam.png`.
6. **Properties:** category *Utilities & tools*; privacy policy URL as above; age rating questionnaire: no user-generated public content and no data collection → *Everyone* / 3+.
7. **Submit.** Review usually takes 1–3 days. Then add the "Get it from Microsoft" badge to the website. Once there's a Store link, I can add it to the page.

### Store listing text
**Name:** PhoneBeam

**Short description (≤100 chars):** Send files, photos and text between your PC and phone. Encrypted, no account, no upload.

**Description:**
PhoneBeam moves files between your Windows PC and your phone (iPhone or Android) in seconds. Open PhoneBeam, scan the QR code with your phone's camera, and send files, photos, whole folders, text or links in either direction. Nothing to install on the phone.

• End-to-end encrypted: a random AES-256 key is made on your PC and shared only through the QR code. No one else, not even the developer, can see your files.
• Device to device: files go straight between your devices over WebRTC. Nothing is uploaded or stored.
• Previews: open received images, videos, audio, PDFs and code right in the app.
• Save all as ZIP, Save to Photos on the phone, and transfers that resume if Wi-Fi drops.
• Live screen and camera sharing, with fingerprint-verified encryption.
• Several devices in one room.
• Paste screenshots with Ctrl+V; drag and drop files and folders.
• Free, no ads, no account, no tracking.

**What's new:** First release.

**Keywords (up to 7):** file transfer, send files to phone, PC to phone, AirDrop for Windows, share files, QR code, encrypted

**Feature list:** End-to-end encrypted file transfer · QR code pairing · Works with iPhone and Android · Previews for images, video, PDF · Folder sending and ZIP download · Screen and camera sharing · Resumable transfers

## PyPI: `pip install phonebeam`
The package is in `python/`, built and tested. To publish:
1. Sign in at https://pypi.org (you already publish biblioaudit and root-viewer there). Go to *Account settings* → *API tokens* → *Add API token*, scope "Entire account" for the first upload.
2. In PowerShell:
   ```powershell
   cd "$HOME\Desktop\file-share\python"
   python -m pip install --upgrade build twine
   python -m build
   python -m twine upload dist/*
   ```
   When asked, the username is `__token__` and the password is the token (starting `pypi-`).
3. For later releases, bump `__version__` in `src/phonebeam/__init__.py`, delete `dist/`, and repeat step 2.
