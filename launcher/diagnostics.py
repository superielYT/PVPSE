"""Local-only diagnostics. Never exports credentials, raw crash reports, logs, or save worlds."""
import json, platform, os, time, zipfile, re, io, struct
from pathlib import Path
from engine import MC_VERSION, PVPSE_VERSION, LAUNCHER_VERSION, FABRIC_LOADER

def backup_preferences(root: Path) -> Path:
    base=root/"backups"
    if base.is_symlink(): raise ValueError("Unexpected backup symlink")
    base.mkdir(exist_ok=True)
    data={}
    allowed={"ram","profile","sound","motion","updates","client_auto_updates","accent","glow","version","language"}
    for name in ("settings.json","local-profiles.json"):
        path=root/name
        if not path.is_file() or path.is_symlink() or path.stat().st_size>1024*1024: continue
        def clean(v):
            if isinstance(v,dict):
                return {k:clean(x) for k,x in v.items() if k in allowed}
            if isinstance(v,(str,int,float,bool)) or v is None:return v
            return None
        raw=json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw,dict):continue
        if name=="settings.json": data[name]=clean(raw)
        else:
            from local_profiles import clean_name,prefs
            valid={}
            for n,p in list((raw.get("profiles") or {}).items())[:50]:
                try:valid[clean_name(n)]=prefs(p)
                except (ValueError,TypeError):continue
            data[name]={"active":raw.get("active") if raw.get("active") in valid else "Default","profiles":valid}
    dest=base/("profiles-"+str(time.time_ns())+".json")
    with dest.open("x",encoding="utf-8") as f:json.dump(data,f,indent=2)
    return dest

def version_match(version,predicate):
    """Conservative subset of Fabric predicates; unknown forms never claim compatibility."""
    if isinstance(predicate,list):
        results=[version_match(version,p) for p in predicate]
        return True if True in results else None if None in results else False
    if not isinstance(predicate,str) or not isinstance(version,str):return None
    if predicate.strip()=="*":return True
    def parse(v):
        if not re.fullmatch(r"\d+(?:\.\d+){0,4}",v):return None
        return tuple(int(x) for x in v.split("."))+(0,)*(5-len(v.split(".")))
    v=parse(version)
    if v is None:return None
    results=[]
    for term in predicate.split():
        m=re.fullmatch(r"(>=|<=|>|<|=|~|\^)?(\d+(?:\.\d+){0,4})",term)
        wildcard=re.fullmatch(r"(\d+(?:\.\d+)*)\.(?:x|\*)",term,re.I)
        if wildcard:
            prefix=tuple(map(int,wildcard.group(1).split(".")))
            results.append(v[:len(prefix)]==prefix);continue
        if not m:return None
        op=m.group(1) or "="; target=parse(m.group(2))
        if op=="~":results.append(v>=target and v[:2]==target[:2])
        elif op=="^":
            i=next((i for i,n in enumerate(target) if n),4)
            results.append(v>=target and v[:i+1]==target[:i+1])
        else:results.append({"=":v==target,">=":v>=target,"<=":v<=target,">":v>target,"<":v<target}[op])
    return all(results) if results else None

def audit_mods(root: Path):
    seen={"minecraft":MC_VERSION,"fabricloader":FABRIC_LOADER,"java":"25"}; warnings=[]; count=0; metas=[]
    mods=root/"game"/"mods"
    if mods.is_symlink() or mods.parent.is_symlink():return 0,["Mod folder is a symlink; not scanned."]
    nested_budget=16*1024*1024
    def inspect(jar,depth=0):
        nonlocal nested_budget
        info=jar.getinfo("fabric.mod.json")
        if info.file_size>256*1024:raise ValueError("Large metadata")
        meta=json.loads(jar.read(info))
        if not isinstance(meta,dict):raise ValueError("Invalid metadata")
        mid=meta.get("id")
        if not isinstance(mid,str) or not re.fullmatch(r"[a-z0-9_-]{1,80}",mid):raise ValueError("Invalid mod id")
        if meta.get("environment")=="server":warnings.append("Server-only mod in client directory: "+mid)
        if mid in seen:warnings.append("Duplicate Fabric mod ID: "+mid)
        seen[mid]=str(meta.get("version",""))
        for alias in (meta.get("provides") or [])[:100]:
            if isinstance(alias,str) and re.fullmatch(r"[a-z0-9_-]{1,80}",alias):seen.setdefault(alias,seen[mid])
        metas.append((mid,meta))
        if depth==0:
            for item in (meta.get("jars") or [])[:100]:
                if not isinstance(item,dict) or not isinstance(item.get("file"),str):continue
                try:
                    nested=jar.getinfo(item["file"])
                    if nested.file_size>nested_budget or nested.file_size>4*1024*1024:continue
                    nested_budget-=nested.file_size
                    with zipfile.ZipFile(io.BytesIO(jar.read(nested))) as sub:inspect(sub,1)
                except (KeyError,ValueError,OSError,zipfile.BadZipFile,RuntimeError,TypeError):continue
    for path in sorted(mods.glob("*.jar"))[:256]:
        if path.is_symlink():continue
        count+=1
        try:
            with zipfile.ZipFile(path) as jar:inspect(jar)
        except (OSError,ValueError,KeyError,zipfile.BadZipFile,RuntimeError,TypeError,AttributeError):
            warnings.append("Unreadable or non-Fabric mod metadata (mod "+str(count)+")")
    unknown=0
    for mid,meta in metas:
        for category in ("depends","breaks"):
            requirements=meta.get(category) or {}
            if not isinstance(requirements,dict):continue
            for dep,pred in list(requirements.items())[:100]:
                if not isinstance(dep,str) or not re.fullmatch(r"[a-z0-9_-]{1,80}",dep):continue
                if dep not in seen:
                    if category=="depends":warnings.append(f"{mid}: dependency not found in scanned metadata: {dep}")
                    continue
                match=version_match(seen[dep],pred)
                if match is None:unknown+=1
                elif category=="depends" and not match:warnings.append(f"{mid}: dependency version mismatch: {dep}")
                elif category=="breaks" and match:warnings.append(f"{mid}: declared incompatible with {dep}")
    if unknown:warnings.append(f"{unknown} complex version predicates need Fabric's own resolver.")
    if nested_budget<1024:warnings.append("Nested package scan budget exhausted.")
    return count,warnings[:100]

def crash_summary(root: Path):
    """Classify a bounded local excerpt; never return original crash text."""
    folder=root/"game"/"crash-reports"
    if folder.is_symlink() or folder.parent.is_symlink() or not folder.is_dir():return 0,"No crash reports"
    files=[p for p in folder.glob("*.txt") if p.is_file() and not p.is_symlink()]
    if not files:return 0,"No crash reports"
    try:
        newest=max(files,key=lambda p:p.stat().st_mtime)
        with newest.open("rb") as f:sample=f.read(128*1024).decode("utf-8","replace").lower()
        for markers,label in [
            (("outofmemoryerror","java heap space"),"Heap memory exhaustion"),
            (("mixinapplyerror","invalidmixinexception","mixin transformation"),"Mixin transformation failure"),
            (("modresolutionexception","incompatible mods","requires version"),"Fabric dependency conflict"),
            (("unsupportedclassversionerror",),"Java runtime version mismatch"),
            (("glfw error","opengl error","failed to create window"),"Graphics or window initialization failure"),
            (("unsatisfiedlinkerror","wrong architecture"),"Native library / architecture failure")]:
            if any(m in sample for m in markers):return len(files),label
        return len(files),"Unclassified (review the crash report locally)"
    except OSError:return len(files),"Crash report unreadable"

def mach_arch(path: Path):
    """Read only a Mach-O header; never execute a binary."""
    try:
        with path.open("rb") as f:header=f.read(4096)
        magic=header[:4]
        if magic in (b"\xcf\xfa\xed\xfe",b"\xce\xfa\xed\xfe",b"\xfe\xed\xfa\xcf",b"\xfe\xed\xfa\xce"):
            endian="<" if magic[:1] in (b"\xcf",b"\xce") else ">"
            cpus=[struct.unpack_from(endian+"I",header,4)[0]]
        elif magic in (b"\xca\xfe\xba\xbe",b"\xca\xfe\xba\xbf",b"\xbe\xba\xfe\xca",b"\xbf\xba\xfe\xca"):
            endian=">" if magic[0]==0xca else "<";size=32 if magic in (b"\xca\xfe\xba\xbf",b"\xbf\xba\xfe\xca") else 20
            n=min(32,struct.unpack_from(endian+"I",header,4)[0])
            cpus=[struct.unpack_from(endian+"I",header,8+i*size)[0] for i in range(n)]
        else:return "unknown"
        return "+".join(sorted({{0x0100000c:"arm64",0x01000007:"x86_64"}.get(cpu,"other") for cpu in cpus}))
    except (OSError,struct.error):return "unknown"

def diagnostic_report(root: Path) -> str:
    from hardware import detect_hardware
    count,warnings=audit_mods(root)
    crashes,classification=crash_summary(root)
    hw=detect_hardware()
    lines=[f"PVPSE launcher {LAUNCHER_VERSION} | client {PVPSE_VERSION} | Minecraft {MC_VERSION}",
           f"OS: {platform.system()} {platform.release()} | Process: {hw['architecture']} | Hardware: {hw['native_architecture']}",
           f"Logical CPU cores: {hw['cores']} | RAM: {hw['ram_gb'] or 'unknown'} GB",
           f"Mod packages examined: {count} | Crash reports present: {crashes} | {classification}",
           "Metadata scan only; no full compatibility guarantee.",*warnings]
    if platform.system()=="Darwin":
        candidates=list((root/"runtime"/"runtime").glob("*/mac-os*/*/jre.bundle/Contents/Home/bin/java"))[:16]
        archs=sorted({mach_arch(p) for p in candidates})
        lines.append("Official runtime binary architecture: "+(", ".join(archs) or "not detected"))
        if hw["native_architecture"]=="arm64" and hw["architecture"]!="arm64":lines.append("Launcher runs under translation; use the ARM64 preview on Apple Silicon.")
    if platform.system()=="Windows":
        from pc_support import pe_architecture, java_arch_warning
        candidates=list((root/"runtime"/"runtime").glob("*/windows*/*/bin/java.exe"))[:16]
        archs=sorted({pe_architecture(p) for p in candidates})
        lines.append("Windows Java architecture: "+(", ".join(archs) or "not detected"))
        for candidate in candidates:
            warning=java_arch_warning(candidate,hw["native_architecture"])
            if warning and warning not in lines:lines.append(warning)
        if hw["native_architecture"]=="ARM64":lines.append("Windows ARM64: x64 preview runs under emulation if supported; native ARM64 launcher is not built.")
    return "\n".join(lines)
