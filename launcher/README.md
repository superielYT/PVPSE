# PVPSE Launcher 3.8.0 — Developer Preview

An independent, original desktop application that is designed to install and launch
the licensed Minecraft Java Edition 26.1.2 with Fabric 0.19.3 and PVPSE 5.6.0.
It does not depend on launching the official Minecraft Launcher executable.
The built-in PVPSE mod remains Fabric-based; the launcher handles the setup.

## Current status
- Working source for the launcher UI, secure browser OAuth flow, isolated installation,
  package integrity checks, progress feedback and real Java process startup.
- Engine unit tests use mocks. Live Microsoft/Xbox/Minecraft authentication, a full game launch with a licensed account still needs verification.
- PVPSE's **own approved** public Microsoft client ID is required for actual sign-in.
  An ordinary Azure application registration alone may not grant Minecraft API access.
  Never enter a client secret, Microsoft password, someone else's client ID or account token.
  If access is denied, the launcher stops. There is no offline/cracked or age-control bypass.
- No Microsoft token or password is saved to disk. Tokens remain in process memory;
  the generated Java command is never printed. Preferences contain public app ID, profile, RAM and interface preferences.

## Windows developer setup
Download the launcher source directory, extract it, install Python 3.11 or newer
then create a virtual environment and install `requirements.txt` (includes Qt). Run `python launcher.py`. Open the app and enter the
Application (client) ID for PVPSE's approved public client. The callback address
used by the launcher is `http://localhost:8765/`; configure that exact loopback
redirect in your own authorized app registration. The app opens the system browser
for sign-in and checks the OAuth state and PKCE verifier. If your family/account
settings require approval, follow the normal Microsoft process.

## Build an executable
The preview workflow uses PyInstaller 6.16.0 to build the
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

## Windows 3.5 preview
- Windows x64 portable EXE: extract the Actions artifact into a normal user folder. No administrator privileges or system Java installation are required. The executable remains unsigned; don't bypass security warnings.
- The artifact includes a SHA-256 checksum and usage instructions. Windows ARM64 is not a native build; 32-bit Windows is not supported.
- Local preflight checks writable game storage, free space (5 GB before install, 1 GB before play), RAM allocation and incompatible Windows Java executable architectures. Storage thresholds are conservative minimums, not a guarantee of total install size.
- Native CPU architecture is shown in diagnostics; launching Java avoids an extra console window. Game folder opens the selected isolated Minecraft version.
- CI tests source and packaged UI startup without real authentication; actual game launch and FPS depend on hardware and a valid licensed account.

## Launcher 3.7.0
- Official PVPSE 5.5.0 pinned to the SHA-256 of the JAR from the successful release workflow. Verified 5.4.2 and 5.4.3 installations can be safely backed up.
- Optional compatible releases through 5.6 are checked against the exact repository, asset digest and Minecraft/Fabric metadata; no unsigned launcher executable is auto-installed.
- On-demand CPU and GPU model detection on macOS and Windows. The scan displays device models only; it is not GPU utilization monitoring or a benchmark. A button opens local-browser FPS report analysis.
- Packaged Windows and macOS smoke tests gate artifact upload. These remain unsigned previews, and live Microsoft sign-in is not confirmed.

## Launcher 3.8.0
- Three quick visual quality choices: Performance (Turbo), Balanced and Visual. Advanced presets remain available.
- Visual and Balanced explicitly manage supported graphics options; the original values and manual edits can be restored. All named profiles retain VSync OFF. Launcher presets adjust vanilla graphics options; choose the separate in-game PVPSE appearance profile for its HUD/menu effects.
- Verified official 5.6.0 JAR is now pinned; optional compatible 5.7 releases are checked using official asset hashes and exact Fabric/Minecraft metadata.
