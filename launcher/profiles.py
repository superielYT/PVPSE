"""Validated, local-only performance preferences and release discovery."""
import json
import re
import urllib.request
from pathlib import Path
from engine import LAUNCHER_VERSION, LauncherError

PROFILES = {
    "Competitive": {"renderDistance": 6, "simulationDistance": 5, "maxFps": 120, "enableVsync": "false", "entityDistanceScaling": 0.75},
    "Balanced": {"renderDistance": 10, "simulationDistance": 8, "maxFps": 120, "enableVsync": "false", "entityDistanceScaling": 1.0},
    "Visual": {"renderDistance": 16, "simulationDistance": 10, "maxFps": 60, "enableVsync": "true", "entityDistanceScaling": 1.0},
}
RELEASES = "https://api.github.com/repos/superielYT/PVPSE/releases?per_page=30"
RELEASE_PAGE = "https://github.com/superielYT/PVPSE/releases"

def apply_profile(root: Path, profile: str):
    if profile == "Custom": return
    if profile not in PROFILES: raise LauncherError("Unknown performance profile.")
    game = root / "game"
    game.mkdir(parents=True, exist_ok=True)
    file = game / "options.txt"
    if file.is_symlink(): raise LauncherError("Unexpected options file link.")
    if not file.exists():
        # Minecraft creates its own initial configuration on first startup.
        # Avoid creating an unversioned options file that triggers migration.
        return
    lines = file.read_text(encoding="utf-8").splitlines()
    values = {k: str(v) for k,v in PROFILES[profile].items()}
    output = [line for line in lines if line.partition(":")[0] not in values]
    output += [f"{key}:{value}" for key,value in values.items()]
    if not (game / "options.pvpse-backup.txt").exists():
        (game / "options.pvpse-backup.txt").write_bytes(file.read_bytes())
    pending = game / "options.pvpse.tmp"
    if pending.is_symlink(): raise LauncherError("Unexpected temporary options file link.")
    pending.write_text("\n".join(output)+"\n", encoding="utf-8")
    pending.replace(file)

def newer_release(releases, installed=LAUNCHER_VERSION):
    def version(t):
        m = re.fullmatch(r"launcher-v(\d+)\.(\d+)\.(\d+)", t)
        return tuple(map(int,m.groups())) if m else None
    current = version("launcher-v"+installed)
    candidates = []
    for row in releases:
        if not isinstance(row, dict) or row.get("draft") or row.get("prerelease"): continue
        v = version(str(row.get("tag_name","")))
        if v and current and v > current: candidates.append((v,row["tag_name"]))
    return max(candidates)[1] if candidates else None

def check_updates():
    req=urllib.request.Request(RELEASES, headers={"User-Agent":"PVPSE-Launcher/"+LAUNCHER_VERSION,"Accept":"application/vnd.github+json"})
    # No executables are downloaded or run by this preview.
    with urllib.request.urlopen(req,timeout=10) as response:
        if response.geturl()!=RELEASES: raise LauncherError("Unexpected update response.")
        payload=json.loads(response.read(2*1024*1024))
    if not isinstance(payload,list): raise LauncherError("Invalid update response.")
    return newer_release(payload)
