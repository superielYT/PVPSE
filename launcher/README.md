# PVPSE Launcher 2.2.1 — Developer Preview

An independent, original desktop application that is designed to install and launch
the licensed Minecraft Java Edition 26.1.2 with Fabric 0.19.3 and PVPSE 5.2.0.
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
  the generated Java command is never printed. Preferences contain only public app ID, memory, profile and UI preferences.

## Windows developer setup
Download the launcher source directory, extract it, install Python 3.11 or newer, then run `start-windows.cmd`. It creates an isolated virtual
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

## Ignite 2.0
- Original native Qt interface, responsive navigation and optional transitions and sounds.
- Competitive, Balanced and Visual profiles change actual render distance, simulation distance, FPS cap, VSync and entity distance in the isolated game options. Custom preserves them. Start Minecraft once to generate the options file; presets take effect on subsequent launches. No FPS increase is guaranteed. The original options are backed up.
- Automatic update discovery checks official launcher-vX.Y.Z releases. Executable downloads and installs remain manual pending signed distribution. The pinned game packages are verified/repaired by Play.
- CI builds Windows, Intel macOS and Apple Silicon macOS previews. Mac packages are zipped .app bundles; they are not notarized. Do not bypass macOS security controls.
- Source on macOS: from the launcher directory run `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements.txt`, and `python launcher.py`. Use a Python distribution compatible with PySide6.
- GUI smoke tests and unit tests do not establish live Microsoft authentication or a full Minecraft start. Microsoft approval remains required.

## Ignite 2.1
Local profiles can be created and selected without internet access. They store only performance and UI preferences and do not authenticate a Minecraft account. Licensed Microsoft sign-in is still required to play. Home pointer glow and rounded panels are controlled by the smooth motion preference. The project website opens at the Netlify production URL.

## Launcher 2.2.1
Includes native HUD & Hub with three palettes and module switches. The official PVPSE 5.2.0 release is pinned by its GitHub asset SHA-256. A verified older 5.1.1 JAR inside the isolated launcher game directory is backed up only after the new downloads pass verification. Unknown or modified older mods are not removed. No Minecraft license or account checks are changed.
