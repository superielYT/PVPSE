"""Validated, local-only performance preferences and release discovery."""
import json
import re
import urllib.request
from pathlib import Path
from engine import LAUNCHER_VERSION, LauncherError

PROFILES = {
    "Competitive": {"renderDistance": 6, "simulationDistance": 5, "maxFps": 120, "enableVsync": "false", "entityDistanceScaling": 0.75},
    "Balanced": {"renderDistance": 10, "simulationDistance": 8, "maxFps": 120, "enableVsync": "false", "entityDistanceScaling": 1.0, "entityShadows": "false", "particles": 1, "biomeBlendRadius": 2, "ao": "true", "improvedTransparency": "false", "cutoutLeaves": "true", "renderClouds": '"fast"'},
    "Turbo": {"renderDistance": 4, "simulationDistance": 5, "maxFps": 240, "enableVsync": "false", "entityDistanceScaling": 0.5, "entityShadows": "false", "particles": 2, "biomeBlendRadius": 0, "ao": "false", "improvedTransparency": "false", "cutoutLeaves": "true", "weatherRadius": 0, "menuBackgroundBlurriness": 0, "chunkFade": 0.0, "renderClouds": '"off"'},
    "Low power": {"renderDistance": 6, "simulationDistance": 5, "maxFps": 60, "enableVsync": "false", "entityDistanceScaling": 0.75, "entityShadows": "false", "particles": 1, "biomeBlendRadius": 0, "menuBackgroundBlurriness": 0},
    "High refresh": {"renderDistance": 8, "simulationDistance": 6, "maxFps": 240, "enableVsync": "false", "entityDistanceScaling": 0.75, "entityShadows": "false", "particles": 1, "biomeBlendRadius": 1},
    "Visual": {"renderDistance": 16, "simulationDistance": 10, "maxFps": 60, "enableVsync": "false", "entityDistanceScaling": 1.0, "entityShadows": "true", "particles": 0, "biomeBlendRadius": 3, "ao": "true", "improvedTransparency": "true", "cutoutLeaves": "false", "weatherRadius": 4, "menuBackgroundBlurriness": 2, "chunkFade": 0.1, "renderClouds": '"fancy"'},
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
    original={k:v for line in lines if ":" in line for k,_,v in [line.partition(":")]}
    required={"renderDistance","simulationDistance","maxFps","enableVsync","entityDistanceScaling"}
    values={k:v for k,v in values.items() if k in required or k in original}
    ledger=game/"options.pvpse-managed.json"
    backup=game/"options.pvpse-backup.txt"
    if ledger.is_symlink() or backup.is_symlink():raise LauncherError("Unexpected profile backup link.")
    if not backup.exists():backup.write_bytes(file.read_bytes())
    prior=read_managed(ledger)
    changes={}
    for key,entry in prior.items():
        if original.get(key)==entry["applied"] and key not in values:changes[key]=entry["before"]
    managed={}
    for key,value in values.items():
        entry=prior.get(key)
        before=entry["before"] if entry and original.get(key)==entry["applied"] else original.get(key)
        managed[key]={"before":before,"applied":value}
        changes[key]=value
    write_options(file,lines,changes)
    atomic_text(ledger,json.dumps(managed,indent=2))

def atomic_text(file,text):
    pending=file.with_name(file.name+".tmp")
    if pending.is_symlink() or file.is_symlink():raise LauncherError("Unexpected settings file link.")
    pending.write_text(text,encoding="utf-8")
    pending.replace(file)

def read_managed(path):
    if path.is_symlink():raise LauncherError("Unexpected profile ledger link.")
    try:data=json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:return {}
    except (ValueError,OSError) as exc:raise LauncherError("Profile restore data could not be read.") from exc
    if not isinstance(data,dict):raise LauncherError("Invalid profile restore data.")
    allowed=set().union(*(p.keys() for p in PROFILES.values()))
    if any(k not in allowed or not isinstance(v,dict) or set(v)!={"before","applied"} or not isinstance(v["applied"],str) or (v["before"] is not None and not isinstance(v["before"],str)) or any("\n" in str(x) or "\r" in str(x) for x in v.values()) for k,v in data.items()):raise LauncherError("Invalid profile restore data.")
    return data

def write_options(file,lines,changes):
    output=[line for line in lines if line.partition(":")[0] not in changes]
    output += [f"{key}:{value}" for key,value in changes.items() if value is not None]
    updated="\n".join(output)+"\n"
    if updated!=file.read_text(encoding="utf-8"):atomic_text(file,updated)

def restore_profile(root):
    game=root/"game";file=game/"options.txt";ledger=game/"options.pvpse-managed.json"
    if file.is_symlink() or ledger.is_symlink():raise LauncherError("Unexpected options file link.")
    if not file.exists() or not ledger.exists():return False
    lines=file.read_text(encoding="utf-8").splitlines()
    current={k:v for line in lines if ":" in line for k,_,v in [line.partition(":")]}
    changes={k:v["before"] for k,v in read_managed(ledger).items() if current.get(k)==v["applied"]}
    write_options(file,lines,changes)
    atomic_text(ledger,"{}")
    return bool(changes)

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
