"""Local-only diagnostics. Never opens credentials, logs, or save worlds."""
import json, platform, os, time, zipfile
from pathlib import Path
from engine import MC_VERSION, PVPSE_VERSION, LAUNCHER_VERSION

def backup_preferences(root: Path) -> Path:
    base=root/"backups"
    if base.is_symlink(): raise ValueError("Unexpected backup symlink")
    base.mkdir(exist_ok=True)
    data={}
    allowed={"ram","profile","sound","motion","updates","accent","glow","version","language"}
    for name in ("settings.json","local-profiles.json"):
        path=root/name
        if not path.is_file() or path.is_symlink() or path.stat().st_size>1024*1024: continue
        def clean(v):
            if isinstance(v,dict):
                return {k:clean(x) for k,x in v.items() if k in allowed or k in {"active","profiles","items"} or isinstance(x,dict)}
            if isinstance(v,(str,int,float,bool)) or v is None:return v
            return None
        data[name]=clean(json.loads(path.read_text(encoding="utf-8")))
    dest=base/("profiles-"+str(time.time_ns())+".json")
    with dest.open("x",encoding="utf-8") as f:json.dump(data,f,indent=2)
    return dest

def audit_mods(root: Path):
    seen=set(); warnings=[]; count=0
    mods=root/"game"/"mods"
    if mods.is_symlink():return 0,["Mod folder is a symlink; not scanned."]
    for path in sorted(mods.glob("*.jar"))[:256]:
        if path.is_symlink():continue
        count+=1
        try:
            with zipfile.ZipFile(path) as jar:
                info=jar.getinfo("fabric.mod.json")
                if info.file_size>256*1024:raise ValueError("Large metadata")
                meta=json.loads(jar.read(info))
                mid=meta.get("id")
                if not isinstance(mid,str) or not mid.replace("_","").replace("-","").isalnum():raise ValueError("Invalid id")
                if mid in seen:warnings.append("Duplicate Fabric mod ID: "+mid[:80])
                seen.add(mid)
        except (OSError,ValueError,KeyError,zipfile.BadZipFile):
            warnings.append("Unreadable or non-Fabric mod metadata (mod "+str(count)+")")
    return count,warnings

def diagnostic_report(root: Path) -> str:
    count,warnings=audit_mods(root)
    crashes=root/"game"/"crash-reports"
    crash_count=0 if crashes.is_symlink() else len(list(crashes.glob("*.txt"))) if crashes.is_dir() else 0
    lines=[f"PVPSE launcher {LAUNCHER_VERSION} | client {PVPSE_VERSION} | Minecraft {MC_VERSION}",
           f"OS: {platform.system()} {platform.release()} | Architecture: {platform.machine()}",
           f"Logical CPU cores: {os.cpu_count() or 'unknown'}",
           f"Mod packages examined: {count} | Crash reports present: {crash_count}",
           "Metadata scan only; no full compatibility guarantee.",*warnings]
    return "\n".join(lines)
