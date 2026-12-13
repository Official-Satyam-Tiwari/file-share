# Launch kit for PhoneBeam

Link: https://official-satyam-tiwari.github.io/phonebeam/

Already done:
- Sitemap entry and `llms.txt` entry added.
- Bing, Yandex, Seznam and Naver notified via IndexNow (accepted, 2026-12-13).

Needs you, signed in:
- **Google Search Console:** your site is already verified. Open *URL Inspection*, paste the link and click *Request indexing*. Then *Sitemaps* → resubmit `sitemap.xml`.
- **Bing Webmaster Tools** (optional): you can import the site from Search Console in one click.
- The posts below. Post each by hand; most communities ban accounts that post automated or near-identical text in several places at once.

---

## Show HN (news.ycombinator.com/submit)
**Title:** Show HN: PhoneBeam – encrypted PC-to-phone file transfer in the browser, no app

**Text:**
I kept emailing files to myself to get them from my laptop to my phone, so I built this. You open the page on one device and scan the QR code with the other. Files, photos, folders, text or a live screen share then go device to device over WebRTC.

- The AES-256-GCM key is generated in the browser and lives only in the URL fragment (the QR code), so the PeerJS signalling server never sees it. Every chunk is encrypted, with a direction and counter in the authenticated data.
- When no direct path exists (phones on carrier NAT), it falls back to a free HTTP relay (Piping Server) that only ever sees ciphertext. It's slow, but it works.
- Screen and camera streams use WebRTC's DTLS-SRTP. The two ends compare DTLS fingerprints over the AES channel, so a malicious signalling server can't MITM the call.
- Rooms with several devices, resumable transfers, previews (PDF, images, video, code), ZIP-all, and an installable PWA with an Android share target.
- One static HTML file, no build step, no backend. It's hosted on GitHub Pages.

Happy to hear about the crypto design or anything that breaks on your device.

## Reddit
Read each subreddit's rules first. Post on different days, and write a different first line for each.

**r/InternetIsBeautiful:** "PhoneBeam: scan a QR code and send files between your PC and phone, encrypted, no app or account"

**r/webdev, Showoff Saturday:** "I built a single-file WebRTC file sharer with AES-GCM in the URL fragment, relay fallback, resumable transfers and verified screen sharing." Include 2–3 lines on what was hard: the browser's ~6 connections per host deadlocking the relay, and resume over reconnects.

**r/privacy or r/privacytoolsIO:** focus on the key-in-fragment design and the fact that nothing is stored. Be upfront that the signalling server and the relay are third-party services that only see ciphertext.

**r/iphone or r/android:** "Easiest way I've found to get files from a Windows PC to an iPhone without iTunes or cables." Lead with how to use it, not the tech.

## Product Hunt (producthunt.com/posts/new)
- **Name:** PhoneBeam
- **Tagline:** Send files PC ⇄ phone. Encrypted, no app, no account.
- **Topics:** Productivity, Privacy, Web App, Open Source
- **Gallery:** `og-phonebeam.png`, plus screenshots of pairing, the file list with previews, and a screen share.
- **First comment:** use the HN text, made more casual.

## X / LinkedIn
Got tired of emailing files to myself, so I built PhoneBeam 📱⇄💻

Scan a QR code → send files, photos, folders, text or your screen between any computer and phone. End-to-end encrypted in the browser, peer to peer, nothing uploaded, no app.

https://official-satyam-tiwari.github.io/phonebeam/

## Free directories (each needs a sign-up)
AlternativeTo (list it as an alternative to AirDrop, Snapdrop and SHAREit) · SaaSHub · Uneed · Fazier · BetaList · Indie Hackers "Show IH" · There's An AI For That (only if relevant: it isn't AI, so skip).
