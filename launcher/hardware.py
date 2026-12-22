"""Hardware overview: local only, no automatic changes or telemetry."""
import os, platform, subprocess, sys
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
    return {"architecture":platform.machine(),"system":platform.system(),"cores":os.cpu_count() or 1,"ram_gb":gb,"recommended":recommendation}
