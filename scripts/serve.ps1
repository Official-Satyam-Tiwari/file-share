# Serve the app locally at http://127.0.0.1:8765/ (Web Crypto needs localhost or HTTPS).
# Test two devices with two browser tabs; add ?relay to the joining link to force the backup relay.
python -m http.server 8765 --bind 127.0.0.1 -d "$PSScriptRoot\..\app"
