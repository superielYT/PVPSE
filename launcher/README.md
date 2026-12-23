# PVPSE Launcher 0.1.0 — Developer Preview

An independent, original desktop application that is designed to install and launch
the licensed Minecraft Java Edition 26.1.2 with Fabric 0.19.3 and PVPSE 5.1.1.
It does not depend on launching the official Minecraft Launcher executable.
The built-in PVPSE mod remains Fabric-based; the launcher handles the setup.

## Current status
- Working source for the launcher UI, secure browser OAuth flow, isolated installation,
  package integrity checks, progress feedback and real Java process startup.
- Engine unit tests use mocks. Live Microsoft/Xbox/Minecraft authentication, Windows
  GUI startup and a full game launch still need verification.
- PVPSE's **own approved** public Microsoft client ID is required for actual sign-in.
  An ordinary Azure application registration alone may not grant Minecraft API access.
  Never enter a client secret, Microsoft password, someone else's client ID or account token.
  If access is denied, the launcher stops. There is no offline/cracked or age-control bypass.
- No Microsoft token or password is saved to disk. Tokens remain in process memory;
  the generated Java command is never printed. Preferences contain only RAM and app ID.

## Windows developer setup
Download the launcher source directory, extract it, install Python 3.11 or newer
with Tk support, then run `start-windows.cmd`. It creates an isolated virtual
environment and installs minecraft-launcher-lib 8.0. Open the app and enter the
Application (client) ID for PVPSE's approved public client. The callback address
used by the launcher is `http://localhost:8765/`; configure that exact loopback
redirect in your own authorized app registration. The app opens the system browser
for sign-in and checks the OAuth state and PKCE verifier. If your family/account
settings require approval, follow the normal Microsoft process.

## Build an executable
Run `build-windows.cmd` on Windows with Python installed. PyInstaller builds the
one-file desktop executable at `dist/PVPSE-Launcher.exe`. The built executable
does not require a separate Python installation. It is not code-signed yet.

## Game files
The launcher uses a separate PVPSE Launcher directory under LocalAppData on Windows
(or ~/.pvpse-launcher on other operating systems). Existing Minecraft worlds and
mod installations are not changed. The launcher fetches the game from authorized
Minecraft metadata via minecraft-launcher-lib, installs the Fabric loader,
downloads PVPSE from its official GitHub release and Fabric API from Fabric's
official Maven repository, checks SHA-256 integrity and starts the game using
the official runtime and account-derived credentials. Nothing from Minecraft is
bundled. Users must own Minecraft Java Edition.

## Test
`python -m unittest -v test_engine.py` runs local mock engine tests.
Live launcher testing requires internet connectivity, an approved app registration,
and a licensed account.

Not affiliated with Mojang or Microsoft.

## Ignite Launcher 3.4 preview
- Pinned official PVPSE 5.4.2 JAR (SHA-256 verified); prior 5.4.1 is backed up only if it matches its known digest.
- The Profiles & account page imports/exports portable preferences (JSON, no authentication). Duplicate names import as separate profiles; Default cannot be renamed or removed.
- The Health page runs read-only local storage, installation, hardware and mod metadata checks. No report is sent anywhere.
- Website links use the independent Cloudflare Pages site. Web profile builder: https://pvpse-client-site.pages.dev/profiles.html
- All executable downloads remain unsigned development previews. Live Microsoft login and full game launch still require testing with an approved app and licensed account.
