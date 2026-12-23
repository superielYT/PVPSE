"""Manage only existing local optional JARs in the isolated PVPSE profile."""
from pathlib import Path
import json
import zipfile

def mod_folder(root):
    root=Path(root)
    game=root/"game"
    mods=game/"mods"
    if root.is_symlink() or game.is_symlink() or mods.is_symlink():
        raise ValueError("Unexpected link in the PVPSE game directory.")
    return mods

def managed_file(path):
    name=path.name.lower()
    if name.startswith(("pvpse-","fabric-api-")):
        return True
    try:
        with zipfile.ZipFile(path) as jar:
            info=jar.getinfo("fabric.mod.json")
            if info.file_size>128*1024:return True
            data=json.loads(jar.read(info))
            if not isinstance(data,dict):return True
            return data.get("id") in {"pvp_hud_client","fabric-api","fabricloader","minecraft"}
    except (OSError,ValueError,TypeError,KeyError,zipfile.BadZipFile,RuntimeError):
        return True # Unknown/corrupt packages are never modified automatically.

def list_mods(root):
    folder=mod_folder(root)
    if not folder.is_dir():return []
    result=[]
    for p in sorted(folder.iterdir(),key=lambda x:x.name.casefold()):
        if len(result)>=300:break
        if p.is_symlink() or not p.is_file():continue
        disabled=p.name.lower().endswith(".jar.disabled")
        if not disabled and not p.name.lower().endswith(".jar"):continue
        result.append((p.name,not disabled,managed_file(p)))
    return result

def toggle_mod(root,name):
    if not isinstance(name,str) or not name or Path(name).name!=name or "/" in name or "\\" in name:
        raise ValueError("Invalid local package name.")
    folder=mod_folder(root)
    source=folder/name
    if source.is_symlink() or not source.is_file():raise ValueError("Package missing or not a regular file.")
    if managed_file(source):raise ValueError("Required or unrecognized packages cannot be changed here.")
    if name.lower().endswith(".jar.disabled"):
        target=folder/name[:-9]
    elif name.lower().endswith(".jar"):
        target=folder/(name+".disabled")
    else:raise ValueError("Unsupported package.")
    if target.exists() or target.is_symlink():raise ValueError("A package with that name already exists.")
    # Hard-link then unlink ensures no overwrite if another process creates the destination.
    # Both files are in the same folder and on the same volume.
    try:
        target.hardlink_to(source)
        try:source.unlink()
        except OSError:
            target.unlink()
            raise
    except OSError as exc:raise ValueError("Could not change the local package. Check file permissions.") from exc
    return target.name
