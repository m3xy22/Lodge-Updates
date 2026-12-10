import json, os, urllib.request

SLUG = "the-lodge"
WEBHOOK = os.environ["DISCORD_WEBHOOK"]
FORCE = os.environ.get("FORCE") == "true"
UA = {"User-Agent": "m3xy22/Lodge-Updates (github actions)"}

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req) as r:
        return json.load(r)

project = get(f"https://api.modrinth.com/v2/project/{SLUG}")
versions = get(f"https://api.modrinth.com/v2/project/{SLUG}/version")
latest = max(versions, key=lambda v: v["date_published"])

try:
    last = open("last_version.txt").read().strip()
except FileNotFoundError:
    last = ""

if latest["id"] == last and not FORCE:
    print("No new version.")
    raise SystemExit

# First run: save a baseline silently so old versions don't get announced
if last == "" and not FORCE:
    open("last_version.txt", "w").write(latest["id"])
    print("Baseline saved.")
    raise SystemExit

changelog = (latest.get("changelog") or "No changelog provided.")[:1000]
embed = {
    "title": "🎉 The Lodge Modpack — Updated!",
    "url": f"https://modrinth.com/modpack/{SLUG}/version/{latest['version_number']}",
    "description": f"A new version of **The Lodge** is out on Modrinth!",
    "color": 0x1BD96A,
    "thumbnail": {"url": project.get("icon_url") or ""},
    "fields": [
        {"name": "🏷️ Version", "value": latest["version_number"], "inline": True},
        {"name": "📌 Type", "value": latest["version_type"].capitalize(), "inline": True},
        {"name": "🎮 Game Versions", "value": ", ".join(latest["game_versions"]), "inline": True},
        {"name": "🧩 Loaders", "value": ", ".join(l.capitalize() for l in latest["loaders"]), "inline": True},
        {"name": "📝 Changelog", "value": changelog},
    ],
    "timestamp": latest["date_published"],
}
body = json.dumps({"embeds": [embed]}).encode()
req = urllib.request.Request(
    WEBHOOK, data=body, method="POST",
    headers={**UA, "Content-Type": "application/json"},
)
urllib.request.urlopen(req)
open("last_version.txt", "w").write(latest["id"])
print("Posted", latest["version_number"])
