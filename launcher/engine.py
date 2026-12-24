"""PVPSE Launcher engine. The launcher installs from upstream; no Minecraft code is bundled."""
from __future__ import annotations

import hashlib
import os
from pc_support import storage_check, memory_warning, java_arch_warning, popen_options
from hardware import detect_hardware
import json
import re
import subprocess
import threading
import time
import urllib.parse
import urllib.request
import uuid
import webbrowser
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Callable

MC_VERSION = "26.1.2"
FABRIC_LOADER = "0.19.3"
PVPSE_VERSION = "5.6.0"
LAUNCHER_VERSION = "3.8.0"
PVPSE_FILE = f"PVPSE-{PVPSE_VERSION}.jar"
PVPSE_URL = f"https://github.com/superielYT/PVPSE/releases/download/v{PVPSE_VERSION}/{PVPSE_FILE}"
PVPSE_SHA256 = "5198b03e7232e62dfa6077d8826632f9b86185c5297fc7831a4a68a527b14ac7"
PREVIOUS_PVPSE = {"PVPSE-5.5.0.jar":"28205fefae099e8edef60e9ebd24acc59065ad842037af991c6734e0287a8437","PVPSE-5.4.2.jar":"1204191e1744bf1808c5308ab9ac9a443229cb4520de7b6c5a8b01b1682727d4","PVPSE-5.4.3.jar":"f67c714db6b0251390a375f04bc7b94fcd6a63552d14937209ec62c61be7fb1f","PVPSE-5.4.1.jar":"e4929d22b4695e8124133b8b27a35095c21004c03c3071d441327f1a5bb20b0d","PVPSE-5.4.0.jar": "8bfd0586d3aa16db7b17ef6120e1d93078bcce43764a6ee3796ba29ea62c7288","PVPSE-5.3.0.jar": "fee7c2b9c4bd3a71dfcd0755e775e0af10535ad775523eb066811495556ecb53","PVPSE-5.2.0.jar": "b63ba9eee63ed1cac60f106a0422ecdf3162995f27b7f9b067dba217d429e1f1","PVPSE-5.1.1.jar": "638f90f3aa64c4fabab187966470a63efbf820fbc747f09668dd917c4f6b44a4"}
FABRIC_FILE = "fabric-api-0.155.2+26.1.2.jar"
FABRIC_URL = "https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/0.155.2%2B26.1.2/fabric-api-0.155.2%2B26.1.2.jar"
USER_AGENT = "PVPSE-Launcher/" + LAUNCHER_VERSION
REDIRECT_URI = "http://localhost:8765/"
MAX_DOWNLOAD = 100 * 1024 * 1024
Status = Callable[[str], None]
Progress = Callable[[int, int], None]


class LauncherError(Exception):
    """A message safe to display in the UI."""


def library():
    try:
        import minecraft_launcher_lib as mcl
    except ImportError as exc:
        raise LauncherError("Launcher dependency missing. Run the provided setup script.") from exc
    return mcl


def valid_client_id(client_id: str) -> str:
    try:
        result = str(uuid.UUID(client_id.strip()))
        if uuid.UUID(result).int == 0:
            raise ValueError
        return result
    except (ValueError, AttributeError) as exc:
        raise LauncherError("Enter the Application (client) ID of your approved PVPSE public app.") from exc


@dataclass
class Session:
    client_id: str
    name: str
    uuid: str
    access_token: str = field(repr=False)
    refresh_token: str = field(repr=False)
    obtained: float = field(default_factory=time.monotonic)

    @classmethod
    def from_response(cls, client_id: str, data: dict):
        try:
            player_id = uuid.UUID(data["id"]).hex
            name, token = data["name"], data["access_token"]
            refresh = data.get("refresh_token") or ""
            if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_]{3,16}", name):
                raise ValueError
            if not isinstance(token, str) or not token:
                raise ValueError
            return cls(client_id, name, player_id, token, refresh)
        except (KeyError, TypeError, ValueError) as exc:
            raise LauncherError("Minecraft did not return a valid licensed player profile.") from exc


class _CallbackServer(HTTPServer):
    allow_reuse_address = False


def browser_login(client_id: str, status: Status, cancel: threading.Event | None = None,
                  mcl=None) -> Session:
    """Open only the library's Microsoft login URL; receive its PKCE callback locally."""
    client_id = valid_client_id(client_id)
    mcl = mcl or library()
    account = mcl.microsoft_account
    login_url, state, verifier = account.get_secure_login_data(client_id, REDIRECT_URI)
    parsed = urllib.parse.urlsplit(login_url)
    if parsed.scheme != "https" or parsed.hostname not in {"login.microsoftonline.com", "login.live.com"} or parsed.username or parsed.password or parsed.port not in (None, 443):
        raise LauncherError("Unexpected sign-in address. Login stopped.")
    result: dict[str, str] = {}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass  # OAuth codes must never appear in logs.
        def do_GET(self):
            path = urllib.parse.urlsplit(self.path)
            if path.path != "/":
                self.send_error(404)
                return
            params = urllib.parse.parse_qs(path.query)
            if params.get("state") != [state]:
                self.send_error(400, "Invalid authentication state")
                return
            if "error" in params:
                result["error"] = "Sign-in was cancelled or denied by Microsoft."
            elif "code" in params:
                try:
                    result["code"] = account.parse_auth_code_url(REDIRECT_URI.rstrip("/") + self.path, state)
                except Exception:
                    result["error"] = "Invalid login response. Please sign in again."
            else:
                self.send_error(400, "Missing authentication response")
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'none'; style-src 'unsafe-inline'")
            self.end_headers()
            self.wfile.write(b"<html><title>PVPSE</title><body style='background:#141418;color:#fff;font:20px system-ui;padding:40px'>Return to PVPSE Launcher to continue. You can close this tab.</body></html>")

    try:
        with _CallbackServer(("127.0.0.1", 8765), Handler) as server:
            server.timeout = 0.8
            status("Sign in in your browser. Microsoft may ask for account or family approval.")
            if not webbrowser.open(login_url):
                raise LauncherError("Could not open your default browser.")
            deadline = time.monotonic() + 180
            while not result and time.monotonic() < deadline:
                if cancel and cancel.is_set():
                    raise LauncherError("Sign-in cancelled.")
                server.handle_request()
    except OSError as exc:
        raise LauncherError("Local sign-in port 8765 is already in use or unavailable. Close another launcher and try again.") from exc
    if "error" in result:
        raise LauncherError(result["error"])
    if "code" not in result:
        raise LauncherError("Sign-in timed out. Try again.")
    if cancel and cancel.is_set():
        raise LauncherError("Sign-in cancelled.")
    status("Verifying Minecraft account and license…")
    try:
        # No client secret. The library raises AccountNotOwnMinecraft for unlicensed accounts.
        data = account.complete_login(client_id, None, REDIRECT_URI, result["code"], verifier)
        if cancel and cancel.is_set():
            raise LauncherError("Sign-in cancelled.")
        return Session.from_response(client_id, data)
    except Exception as exc:
        raise safe_auth_error(exc) from None


def safe_auth_error(exc: Exception) -> LauncherError:
    name = type(exc).__name__
    if isinstance(exc, LauncherError):
        return exc
    if name == "AzureAppNotPermitted":
        return LauncherError("Microsoft/Minecraft has not approved this PVPSE app for Minecraft API access. Sign-in blocked; no bypass is offered.")
    if name == "AccountNotOwnMinecraft":
        return LauncherError("This Microsoft account does not have a verified Minecraft: Java Edition license/profile.")
    if name == "InvalidRefreshToken":
        return LauncherError("Your Microsoft session expired. Sign in again.")
    return LauncherError("Microsoft/Xbox/Minecraft sign-in was not completed. Check your connection, app approval and account/family settings, then try again.")


def refresh_session(session: Session, mcl=None) -> Session:
    if time.monotonic() - session.obtained < 2400:
        return session
    if not session.refresh_token:
        raise LauncherError("Your session expired. Sign in again.")
    try:
        account = (mcl or library()).microsoft_account
        data = account.complete_refresh(session.client_id, None, REDIRECT_URI, session.refresh_token)
        return Session.from_response(session.client_id, data)
    except Exception as exc:
        raise safe_auth_error(exc) from None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def trusted_https(url: str) -> bool:
    p = urllib.parse.urlsplit(url)
    return p.scheme == "https" and p.hostname in {
        "github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com",
        "github-releases.githubusercontent.com", "maven.fabricmc.net"
    } and p.username is None and p.password is None and p.port in (None, 443)


class _TrustedRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not trusted_https(newurl):
            raise LauncherError("Unexpected download destination. Download stopped.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(_TrustedRedirect())


def open_upstream(url: str):
    if not trusted_https(url):
        raise LauncherError("Untrusted package URL. Download stopped.")
    response = OPENER.open(urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=45)
    if not trusted_https(response.geturl()):
        response.close()
        raise LauncherError("Unexpected download destination.")
    return response


def fetch_checksum(url: str) -> str:
    with open_upstream(url + ".sha256") as response:
        value = response.read(256).decode("ascii").strip().split()[0]
    if not re.fullmatch(r"[0-9a-fA-F]{64}", value):
        raise LauncherError("Upstream dependency checksum is invalid.")
    return value.lower()


def verified_download(url: str, destination: Path, expected: str,
                      status: Status, progress: Progress, opener=open_upstream) -> None:
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected):
        raise LauncherError("Invalid expected checksum.")
    if destination.is_symlink():raise LauncherError("Unexpected package symlink.")
    if destination.exists() and sha256_file(destination) == expected.lower():
        status(f"Verified {destination.name}")
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(destination.name + ".part")
    try:
        if partial.is_symlink() or destination.is_symlink():
            raise LauncherError("Unexpected file link in the managed downloads folder.")
        status(f"Downloading {destination.name}…")
        actual = hashlib.sha256()
        total = 0
        with opener(url) as response, partial.open("wb") as target:
            try: length = int(response.headers.get("Content-Length", 0))
            except (TypeError, ValueError): length = 0
            if length > MAX_DOWNLOAD:
                raise LauncherError("Package exceeds the maximum allowed size.")
            while chunk := response.read(1024 * 128):
                total += len(chunk)
                if total > MAX_DOWNLOAD:
                    raise LauncherError("Package exceeds the maximum allowed size.")
                actual.update(chunk)
                target.write(chunk)
                progress(total, length or MAX_DOWNLOAD)
        if length and total != length:
            raise LauncherError("Incomplete package download. Try again.")
        if actual.hexdigest() != expected.lower():
            raise LauncherError("Package failed its SHA-256 integrity check. The file was not installed.")
        partial.replace(destination)
        status(f"Verified {destination.name}")
    finally:
        if partial.exists() and not partial.is_symlink():
            partial.unlink(missing_ok=True)


def game_paths(root: Path) -> tuple[Path, Path]:
    return root / "runtime", root / "game"


def loader_callbacks(status: Status, progress: Progress) -> dict:
    current_max = 1
    def setmax(maximum):
        nonlocal current_max
        current_max = max(1, int(maximum))
        progress(0, current_max)
    return {"setStatus": lambda s: status(str(s)[:150]), "setProgress": lambda n: progress(int(n), current_max), "setMax": setmax}



@dataclass(frozen=True)
class ClientPackage:
    version: str
    sha256: str
    @property
    def filename(self):return f"PVPSE-{self.version}.jar"
    @property
    def url(self):return f"https://github.com/superielYT/PVPSE/releases/download/v{self.version}/{self.filename}"

def pinned_package():return ClientPackage(PVPSE_VERSION,PVPSE_SHA256)
def patch_version(version):
    if not isinstance(version,str) or not re.fullmatch(r"5\.[4567]\.\d{1,4}",version):return None
    return tuple(map(int,version.split(".")))

def release_package(row):
    """Only approved stable 5.4–5.7 series assets from our exact GitHub repository, with GitHub SHA-256."""
    if not isinstance(row,dict) or row.get("draft") or row.get("prerelease"):return None
    tag=row.get("tag_name")
    if not isinstance(tag,str) or not tag.startswith("v") or patch_version(tag[1:]) is None:return None
    version=tag[1:]
    if patch_version(version)<=patch_version(PVPSE_VERSION):return None
    for a in row.get("assets",[]):
        if not isinstance(a,dict):continue
        digest=a.get("digest","")
        if not isinstance(digest,str) or not re.fullmatch(r"sha256:[0-9a-f]{64}",digest):continue
        package=ClientPackage(version,digest[7:])
        if a.get("name")==package.filename and a.get("browser_download_url")==package.url and 0<a.get("size",0)<=MAX_DOWNLOAD:return package
    return None

def remembered_package(root):
    """Only the previously verified installation record and matching local file."""
    try:
        path=root/"installed.json"
        if path.is_symlink() or path.stat().st_size>64*1024:return None
        row=json.loads(path.read_text())
        v=row.get("pvpse");digest=row.get("pvpse_sha256")
        if patch_version(v) is None or not isinstance(digest,str) or not re.fullmatch(r"[a-f0-9]{64}",digest):return None
        if row.get("minecraft")!=MC_VERSION or row.get("fabric")!=FABRIC_LOADER:return None
        package=ClientPackage(v,digest);jar=root/"game"/"mods"/package.filename
        if patch_version(v)<=patch_version(PVPSE_VERSION) and digest!={**PREVIOUS_PVPSE,PVPSE_FILE:PVPSE_SHA256}.get(package.filename):return None
        if jar.is_symlink() or sha256_file(jar)!=digest:return None
        if patch_version(v)>patch_version(PVPSE_VERSION):validate_compatible_jar(jar,package)
        return package
    except (OSError,ValueError,TypeError,KeyError,LauncherError):return None

def select_client_package(root, auto, status):
    current=remembered_package(root)
    base=current if current and patch_version(current.version)>patch_version(PVPSE_VERSION) else pinned_package()
    if not auto:return base
    url="https://api.github.com/repos/superielYT/PVPSE/releases/latest"
    try:
        req=urllib.request.Request(url,headers={"User-Agent":USER_AGENT,"Accept":"application/vnd.github+json"})
        with urllib.request.urlopen(req,timeout=8) as response:
            if response.geturl()!=url:return base
            data=response.read(1024*1024+1)
        if len(data)>1024*1024:return base
        candidate=release_package(json.loads(data))
        if candidate and patch_version(candidate.version)>patch_version(base.version):return candidate
    except (OSError,ValueError,TypeError,LauncherError):status("Update check unavailable; using the verified installed client.")
    return base

def validate_compatible_jar(jar,package):
    import zipfile
    try:
        with zipfile.ZipFile(jar) as z:
            info=z.getinfo("fabric.mod.json")
            if info.file_size>64*1024:raise ValueError()
            meta=json.loads(z.read(info))
        deps=meta["depends"]
        if meta["id"]!="pvp_hud_client" or meta["version"]!=package.version or meta["environment"]!="client" or deps.get("minecraft")!=MC_VERSION or deps.get("fabricloader")!=">="+FABRIC_LOADER or deps.get("java")!=">=25" or deps.get("fabric-api")!=">=0.155.2":raise ValueError()
    except (OSError,ValueError,KeyError,TypeError,zipfile.BadZipFile,RuntimeError) as exc:
        raise LauncherError("New release is not compatible with this Minecraft/Fabric runtime; keep the verified client.") from None

def known_previous_mods(mods: Path, package=None, known=None) -> list[Path]:
    package=package or pinned_package();known=known or PREVIOUS_PVPSE;
    # Only recognize verified prior PVPSE jars; never other mods.
    previous = []
    for path in mods.glob("*.jar"):
        if path.name.lower().startswith(("pvpse-", "fabric-api-")) and path.name not in {package.filename, FABRIC_FILE}:
            digest = known.get(path.name)
            if not digest or path.is_symlink() or sha256_file(path) != digest:
                raise LauncherError(f"Different or modified PVPSE/Fabric API version found: {path.name}. Back up and move it before continuing.")
            previous.append(path)
    return previous

def backup_previous_mods(root: Path, previous: list[Path], status: Status,known=None) -> None:
    known=known or PREVIOUS_PVPSE;
    if not previous:return
    backup = root / "backups" / "client-mods"
    if backup.is_symlink() or backup.parent.is_symlink():
        raise LauncherError("Unexpected backup directory link.")
    backup.mkdir(parents=True, exist_ok=True)
    for path in previous:
        digest=known.get(path.name)
        if path.is_symlink() or not digest or sha256_file(path)!=digest:
            raise LauncherError("Old PVPSE package changed during installation; backup stopped.")
        target=backup/path.name
        if target.exists() or target.is_symlink():target=backup/f"{path.stem}-{time.time_ns()}.jar"
        path.rename(target)
        status(f"Backed up {path.name}")

def install_client(root: Path, status: Status, progress: Progress, mcl=None,package=None) -> str:
    """Install official vanilla runtime and Fabric, then two pinned, verified jars."""
    warning=storage_check(root, installing=True)
    if warning:raise LauncherError(warning)
    mcl = mcl or library()
    runtime, game = game_paths(root)
    runtime.mkdir(parents=True, exist_ok=True)
    game.mkdir(parents=True, exist_ok=True)
    mods = game / "mods"
    mods.mkdir(exist_ok=True)
    package=package or pinned_package();known={**PREVIOUS_PVPSE,PVPSE_FILE:PVPSE_SHA256}
    remembered=remembered_package(root)
    if remembered:known[remembered.filename]=remembered.sha256
    previous = known_previous_mods(mods,package,known)
    status(f"Installing Minecraft {MC_VERSION} and Fabric {FABRIC_LOADER}…")
    fabric = mcl.mod_loader.get_mod_loader("fabric")
    version = fabric.install(MC_VERSION, str(runtime), loader_version=FABRIC_LOADER, callback=loader_callbacks(status, progress))
    if version != fabric.get_installed_version(MC_VERSION, FABRIC_LOADER):
        raise LauncherError("Fabric installed an unexpected version.")
    staged=None
    if package==pinned_package():verified_download(package.url,mods/package.filename,package.sha256,status,progress)
    else:
        cache=root/"verified-updates"
        if cache.is_symlink():raise LauncherError("Unexpected update folder link.")
        cache.mkdir(exist_ok=True)
        staged=cache/package.filename
        verified_download(package.url,staged,package.sha256,status,progress)
        validate_compatible_jar(staged,package)
        if (mods/package.filename).is_symlink():raise LauncherError("Unexpected mod file link.")
    fabric_hash = fetch_checksum(FABRIC_URL)
    verified_download(FABRIC_URL, mods / FABRIC_FILE, fabric_hash, status, progress)
    if staged is not None:staged.replace(mods/package.filename)
    backup_previous_mods(root, previous, status,known)
    marker = root / "installed.json"
    pending = marker.with_suffix(".tmp")
    pending.write_text(json.dumps({"minecraft":MC_VERSION,"fabric":FABRIC_LOADER,"pvpse":package.version,"pvpse_sha256":package.sha256,"version":version,"fabric_sha256":fabric_hash}, indent=2))
    pending.replace(marker)
    progress(1, 1)
    status("Client installed and verified.")
    return version


def installed_version(root: Path, mcl=None, package=None) -> str | None:
    package=package or remembered_package(root) or pinned_package()
    mcl = mcl or library()
    runtime, game = game_paths(root)
    try:
        marker = json.loads((root / "installed.json").read_text())
        version = mcl.mod_loader.get_mod_loader("fabric").get_installed_version(MC_VERSION, FABRIC_LOADER)
        if marker["version"] != version or marker["minecraft"] != MC_VERSION or marker["pvpse"] != package.version:
            return None
        if marker.get("fabric",FABRIC_LOADER)!=FABRIC_LOADER:return None
        if not (runtime / "versions" / version / (version + ".json")).is_file():
            return None
        mods = game / "mods"
        if sha256_file(mods / package.filename) != package.sha256 or sha256_file(mods / FABRIC_FILE) != marker.get("fabric_sha256"):
            return None
        for path in mods.glob("*.jar"):
            if path.name.lower().startswith(("pvpse-", "fabric-api-")) and path.name not in {package.filename, FABRIC_FILE}:
                return None
        return version
    except (OSError, KeyError, ValueError, TypeError):
        return None


def preflight_launch(root, memory_gb):
    hw=detect_hardware()
    warning=memory_warning(memory_gb,hw["ram_gb"]) or storage_check(root)
    if warning:raise LauncherError(warning)

def preflight_java(path):
    if os.name=="nt":
        warning=java_arch_warning(path,detect_hardware()["native_architecture"])
        if warning:raise LauncherError(warning)

def launch_game(root: Path, session: Session, memory_gb: int, status: Status, mcl=None,package=None):
    """Launch the real Java process through official account-derived credentials."""
    if not isinstance(memory_gb, int) or memory_gb not in (2, 3, 4, 6, 8):
        raise LauncherError("Choose the supported memory setting.")
    preflight_launch(root,memory_gb)
    mcl = mcl or library()
    session = refresh_session(session, mcl)
    version = installed_version(root, mcl,package)
    if version is None:
        raise LauncherError("Install or repair the PVPSE client before launching.")
    runtime, game = game_paths(root)
    vanilla_metadata = runtime / "versions" / MC_VERSION / (MC_VERSION + ".json")
    try:
        metadata = json.loads(vanilla_metadata.read_text())
        java = metadata["javaVersion"]
        if int(java["majorVersion"]) < 25:
            raise LauncherError("Minecraft 26.1.2 requires Java 25 or compatible runtime.")
        java_path = mcl.runtime.get_executable_path(java["component"], str(runtime))
        if not java_path or not Path(java_path).is_file():
            raise LauncherError("Official Java runtime missing. Run Install / Repair again.")
    except (OSError, KeyError, TypeError, ValueError):
        raise LauncherError("Could not verify the official Java runtime. Install / Repair first.") from None
    preflight_java(java_path)
    options = {
        "username": session.name, "uuid": session.uuid, "token": session.access_token,
        "executablePath": str(java_path), "jvmArguments": ["-Xms1G", f"-Xmx{memory_gb}G"],
        "launcherName": "PVPSE Launcher", "launcherVersion": LAUNCHER_VERSION,
        "gameDirectory": str(game), "enableLoggingConfig": True,
    }
    # Never print or persist the generated command: it includes an access token.
    command = mcl.command.get_minecraft_command(version, str(runtime), options)
    try:
        status("Starting licensed Minecraft Java Edition…")
        proc = subprocess.Popen(command, cwd=game, shell=False, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **popen_options())
    except (OSError, ValueError):
        raise LauncherError("Minecraft could not start. Repair the installation and try again.") from None
    return proc, session

# Other game versions are vanilla only, in independent directories; never copy PVPSE there.
VANILLA_VERSIONS = ("1.21.4","1.20.1")
def vanilla_paths(root, version):
    if version not in VANILLA_VERSIONS:
        raise LauncherError("Unsupported vanilla version.")
    base=root/"vanilla"/version
    return base/"runtime",base/"game"

def install_vanilla(root, version, status, progress, mcl=None):
    runtime,game=vanilla_paths(root,version)
    warning=storage_check(root, installing=True)
    if warning:raise LauncherError(warning)
    mcl=mcl or library()
    runtime.mkdir(parents=True,exist_ok=True)
    game.mkdir(parents=True,exist_ok=True)
    mcl.install.install_minecraft_version(version,str(runtime),callback=loader_callbacks(status,progress))
    progress(1,1)
    return version

def launch_vanilla(root,version,session,memory_gb,status,progress,mcl=None):
    runtime,game=vanilla_paths(root,version)
    if memory_gb not in (2,3,4,6,8):raise LauncherError("Choose supported memory.")
    preflight_launch(root,memory_gb)
    mcl=mcl or library()
    session=refresh_session(session,mcl)
    install_vanilla(root,version,status,progress,mcl)
    try:
        meta=json.loads((runtime/"versions"/version/(version+".json")).read_text())
        java=mcl.runtime.get_executable_path(meta["javaVersion"]["component"],str(runtime))
        if not java or not Path(java).is_file():raise LauncherError("Official Java runtime missing.")
    except (OSError,KeyError,ValueError,TypeError):
        raise LauncherError("Could not verify the official Java runtime.") from None
    preflight_java(java)
    options={"username":session.name,"uuid":session.uuid,"token":session.access_token,"executablePath":str(java),"jvmArguments":["-Xms1G",f"-Xmx{memory_gb}G"],"gameDirectory":str(game),"launcherName":"PVPSE Launcher","launcherVersion":LAUNCHER_VERSION}
    command=mcl.command.get_minecraft_command(version,str(runtime),options)
    status("Starting licensed vanilla Minecraft "+version+"…")
    try:
        proc=subprocess.Popen(command,cwd=game,shell=False,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,**popen_options())
    except (OSError,ValueError):raise LauncherError("Minecraft could not start.") from None
    return proc,session

