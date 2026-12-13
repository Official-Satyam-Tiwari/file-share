# phonebeam

Send files and text from your terminal to your phone (iPhone or Android) by scanning a QR code. End-to-end encrypted, no app on the phone, no account.

```
pip install phonebeam
phonebeam send report.pdf
```

A QR code appears in the terminal. Scan it with your phone's camera, and the file arrives in the [PhoneBeam web app](https://official-satyam-tiwari.github.io/phonebeam/), with Preview, Save and Save to Photos buttons.

## Commands
| Command | What it does |
|---|---|
| `phonebeam send FILE...` | Send one or more files, then exit |
| `phonebeam text "hello"` | Send a text, link or password |
| `phonebeam receive -o DIR` | Save whatever the phone sends into DIR |
| `phonebeam` | Interactive: receive, and type a file path or text to send |
| `phonebeam open` | Open the web app in your browser |

## Security
- A random 256-bit AES-GCM key is created on your computer. It travels only inside the QR code link, after the `#`, which browsers never send to a server.
- Every message is encrypted with a fresh IV. The authenticated data covers the direction and a message counter, so the relay can't read, change, drop, replay or reorder anything.
- Your phone shows four emoji; check they match the ones in the terminal.
- Data goes through [Piping Server](https://github.com/nwtgck/piping-server) (`ppng.io`), a free relay that streams data through and stores nothing. It only ever sees ciphertext.
- Transfers resume if the phone reconnects.

## Limits
The terminal uses the HTTP relay rather than a direct WebRTC link, so it's slow (roughly 20 KB/s), which suits documents and photos. For big files, use the web app on both devices: it connects directly.

MIT licensed · by Satyam Tiwari · source: https://github.com/Official-Satyam-Tiwari/file-share
