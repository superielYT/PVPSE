"""Hardware overview: local only, no automatic changes or telemetry."""
import os, platform, subprocess, sys
from pc_support import native_windows_architecture
def detect_hardware():
    ram=None
    try:
        if sys.platform=="darwin":
            ram=int(subprocess.check_output(["/usr/sbin/sysctl","-n","hw.memsize"],timeout=2,text=True))
        elif os.name=="nt":
            import ctypes
            ram_bytes=ctypes.c_ulonglong()
            if ctypes.windll.kernel32.GetPhysicallyInstalledSystemMemory(ctypes.byref(ram_bytes)):
                ram=ram_bytes.value*1024
        else:
            ram=os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")
    except (OSError,ValueError,AttributeError,subprocess.SubprocessError):pass
    gb=round(ram/1024**3,1) if ram and ram>0 else None
    recommendation=2 if gb is None or gb<8 else 4 if gb<16 else 6 if gb<24 else 8
    native=platform.machine()
    if os.name=="nt":native=native_windows_architecture(native)
    if sys.platform=="darwin":
        try:
            if subprocess.check_output(["/usr/sbin/sysctl","-n","hw.optional.arm64"],timeout=2,text=True).strip()=="1":native="arm64"
        except (OSError,subprocess.SubprocessError):pass
    return {"native_architecture":native,"architecture":platform.machine(),"system":platform.system(),"cores":os.cpu_count() or 1,"ram_gb":gb,"recommended":recommendation}

def _device_name(value):
    """Only model names are displayed; discard controls and unrelated fields."""
    if not isinstance(value,str):return None
    value=" ".join(value.split())[:160]
    return value or None

def _parse_apple_graphics(payload):
    import json
    data=json.loads(payload)
    if not isinstance(data,dict):return []
    names=[]
    for item in data.get("SPDisplaysDataType",[])[:16]:
        if not isinstance(item,dict):continue
        name=_device_name(item.get("sppci_model") or item.get("_name"))
        if name and name not in names:names.append(name)
    return names

def _parse_windows_devices(payload):
    import json
    data=json.loads(payload)
    if not isinstance(data,dict):return None,[]
    cpu=_device_name(data.get("CPU"))
    raw=data.get("GPU") or []
    if isinstance(raw,str):raw=[raw]
    names=[]
    if isinstance(raw,list):
        for item in raw[:16]:
            name=_device_name(item)
            if name and name not in names:names.append(name)
    return cpu,names

def detect_device_models():
    """On-demand bounded OS queries; never inspect accounts, serials or game files."""
    cpu=None;gpus=[]
    try:
        if sys.platform=="darwin":
            cpu=_device_name(subprocess.check_output(["/usr/sbin/sysctl","-n","machdep.cpu.brand_string"],timeout=3,text=True))
            raw=subprocess.check_output(["/usr/sbin/system_profiler","SPDisplaysDataType","-json"],timeout=8,text=True,errors="replace")
            if len(raw)<=1024*1024:gpus=_parse_apple_graphics(raw)
        elif os.name=="nt":
            exe=os.path.join(os.environ.get("SystemRoot",r"C:\\Windows"),"System32","WindowsPowerShell","v1.0","powershell.exe")
            query="$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1 -ExpandProperty Name; $gpu = @(Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name); @{CPU=$cpu;GPU=$gpu} | ConvertTo-Json -Compress"
            raw=subprocess.check_output([exe,"-NoProfile","-NonInteractive","-Command",query],timeout=10,text=True,errors="replace",creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            if len(raw)<=65536:cpu,gpus=_parse_windows_devices(raw)
        else:
            cpu=_device_name(platform.processor())
    except (OSError,ValueError,TypeError,subprocess.SubprocessError):pass
    return {"cpu":cpu,"gpus":gpus}
