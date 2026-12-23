"""Cross-platform local preflight and Windows process helpers."""
from pathlib import Path
import os
import shutil
import struct
import subprocess
import tempfile

GIB = 1024**3

def pe_architecture(path):
    """Read only the PE header, never execute a candidate binary."""
    try:
        with Path(path).open("rb") as f:
            header = f.read(64)
            if len(header) != 64 or header[:2] != b"MZ":
                return "unknown"
            offset = struct.unpack_from("<I", header, 60)[0]
            if not 64 <= offset <= 1024 * 1024:
                return "unknown"
            f.seek(offset)
            pe = f.read(6)
            if len(pe) != 6 or pe[:4] != b"PE\0\0":
                return "unknown"
            return {0x8664:"x64",0xAA64:"ARM64",0x14C:"x86"}.get(struct.unpack_from("<H", pe, 4)[0],"unknown")
    except (OSError,ValueError,struct.error):
        return "unknown"

def native_windows_architecture(machine, environ=None):
    environ = os.environ if environ is None else environ
    value = environ.get("PROCESSOR_ARCHITEW6432") or environ.get("PROCESSOR_ARCHITECTURE") or machine
    return {"amd64":"x64","x86_64":"x64","arm64":"ARM64","aarch64":"ARM64","x86":"x86","i386":"x86"}.get(value.lower(),value)

def memory_warning(requested, installed):
    if installed and requested > max(2, int(installed)-2):
        return f"Selected RAM ({requested} GB) leaves less than 2 GB for the OS. Lower the memory allocation in Performance."
    return None

def storage_check(root, installing=False):
    """Check only the isolated launcher directory; never change system policies."""
    try:
        root = Path(root)
        root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=root) as probe:
            probe.write(b"PVPSE")
        free = shutil.disk_usage(root).free
    except OSError:
        return "Launcher folder is not writable. Check its permissions and available space."
    minimum = 5 if installing else 1
    if free < minimum * GIB:
        return f"Less than {minimum} GB free in the launcher drive. Free space before continuing."
    return None

def java_arch_warning(path, native):
    arch = pe_architecture(path)
    if arch == "x86":
        return "The installed Java runtime is 32-bit. Repair the installation to get a supported 64-bit runtime."
    if arch == "ARM64" and native == "x64":
        return "The installed Java runtime is ARM64, but this Windows PC is x64. Repair the installation."
    if native == "x86":
        return "This launcher requires 64-bit Windows."
    return None

def popen_options():
    # Keep Java console hidden on Windows; no shell, no elevation, no security changes.
    return {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
