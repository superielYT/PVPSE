"""Local preferences only; never Minecraft authentication."""
import json,re
from pathlib import Path
DEFAULT="Default"
PRESETS=("Competitive","Balanced","Visual","Turbo","Low power","High refresh","Custom")
RAM=(2,3,4,6,8)
def clean_name(name):
    name=str(name).strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _-]{0,23}",name):
        raise ValueError("Use 1–24 letters, numbers, spaces, underscores or hyphens.")
    return name
def prefs(data):
    data=data if isinstance(data,dict) else {}
    p=data.get("profile","Balanced");r=data.get("ram",4)
    return {"profile":p if p in PRESETS else "Balanced","ram":r if type(r) is int and r in RAM else 4,"sound":data.get("sound") is True,"motion":data.get("motion") is not False}
class LocalProfiles:
    def __init__(self,path,legacy=None):
        self.path=Path(path);self.active=DEFAULT;self.items={DEFAULT:prefs(legacy)}
        try:
            raw=json.loads(self.path.read_text(encoding="utf-8"))
            for name,data in list(raw.get("profiles",{}).items())[:50]:
                try:
                    name=clean_name(name)
                    if name!=DEFAULT and any(n.casefold()==name.casefold() for n in self.items):continue
                    self.items[name]=prefs(data)
                except (ValueError,TypeError):continue
            if raw.get("active") in self.items:self.active=raw["active"]
        except (OSError,ValueError,TypeError,AttributeError):pass
    def add(self,name):
        name=clean_name(name)
        if any(n.casefold()==name.casefold() for n in self.items):raise ValueError("A local profile with this name already exists.")
        if len(self.items)>=50:raise ValueError("Maximum of 50 local profiles.")
        self.items[name]=prefs(self.items[self.active]);return name
    def switch(self,name,current):
        if name not in self.items:raise ValueError("Unknown local profile.")
        self.items[self.active]=prefs(current);self.active=name
        return dict(self.items[name])
    def save(self,current):
        self.items[self.active]=prefs(current)
        temp=self.path.with_suffix(".tmp")
        if temp.is_symlink() or self.path.is_symlink():raise OSError("Unexpected preference file link.")
        temp.write_text(json.dumps({"active":self.active,"profiles":self.items},indent=2),encoding="utf-8")
        temp.replace(self.path)

PROFILE_FORMAT="pvpse-profile"
MAX_PROFILE_BYTES=8192

def portable_profile(name, settings):
    """Only explicit preferences are serialized; authentication never travels."""
    return {"format":PROFILE_FORMAT,"version":1,"name":clean_name(name),"prefs":prefs(settings)}

def decode_profile(text):
    if not isinstance(text,str) or len(text.encode("utf-8"))>MAX_PROFILE_BYTES:
        raise ValueError("Profile file is too large.")
    try: raw=json.loads(text)
    except (ValueError,TypeError):raise ValueError("Invalid profile JSON.") from None
    if not isinstance(raw,dict) or set(raw)!={"format","version","name","prefs"} or raw.get("format")!=PROFILE_FORMAT or type(raw.get("version")) is not int or raw["version"]!=1:
        raise ValueError("Not a supported PVPSE profile.")
    name=clean_name(raw["name"]) if isinstance(raw["name"],str) else None
    data=raw["prefs"]
    if name is None or not isinstance(data,dict) or set(data)!={"profile","ram","sound","motion"} or data!=prefs(data) or type(data["ram"]) is not int or type(data["sound"]) is not bool or type(data["motion"]) is not bool:
        raise ValueError("Invalid profile settings.")
    return name,prefs(data)

def import_profile(profiles, text):
    name,data=decode_profile(text)
    if len(profiles.items)>=50:raise ValueError("Maximum of 50 local profiles.")
    original=name
    taken={x.casefold() for x in profiles.items}
    for i in range(2,52):
        if name.casefold() not in taken:break
        suffix=f" {i}"
        name=original[:24-len(suffix)].rstrip()+suffix
    if name.casefold() in taken:raise ValueError("Choose a different profile name.")
    profiles.items[name]=data
    return name
