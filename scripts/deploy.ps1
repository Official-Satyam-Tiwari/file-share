# Copy the app into the website repo (as /phonebeam/) and show what changed there.
# Then commit and push from the website repo yourself.
param([string]$Site = "$PSScriptRoot\..\..\My_Website")
$dest = Join-Path $Site 'phonebeam'
New-Item -ItemType Directory -Force $dest | Out-Null
Copy-Item "$PSScriptRoot\..\app\*" $dest -Recurse -Force
Copy-Item "$PSScriptRoot\..\og-phonebeam.png" (Join-Path $Site 'assets\img\og-phonebeam.png') -Force
git -C $Site status --short
