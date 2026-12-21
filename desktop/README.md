# PVPSE Desktop 0.2 Preview

Own desktop companion, packaged as a Windows NSIS EXE and macOS DMG/APP (Apple Silicon and Intel). Warm Minecraft-inspired UI, subtle animations, reduced-motion support, optional completion sound, Minecraft-instance picker, mod inventory and Java detection.

Not yet a full Minecraft launcher: authentication, automatic Minecraft/Fabric installation and game startup remain future work. Use an existing Minecraft Java 26.1.2 / Fabric 0.19.3+ installation and its launcher. The app itself bundles its Electron runtime; gameplay needs Java 25. No Microsoft credentials are requested or stored.

PVPSE 5.1.1 and Fabric API are embedded. Optional Sodium, Lithium, FerriteCore and ImmediatelyFast versions are pinned in catalog.json and verified against SHA-512 before installation. Source version metadata was checked against Modrinth's 26.1.2/Fabric listings. Downloads need internet. No measured FPS claim or complete stack play-test is implied.

The app only installs into a chosen existing Minecraft instance, detects renamed duplicates through mod metadata, verifies embedded payloads, and never overwrites existing mod files. Close Minecraft before installing. Package builds and core tests run on actual Windows/macOS CI runners; interactive GUI and Minecraft integration testing are still required. Preview packages are unsigned and not notarized.

Development: npm ci; node scripts/prepare.cjs; npm test; npm start.
Packaging: npm run dist -- --win --x64 / --mac --arm64 / --mac --x64, on the matching OS.
The GitHub workflow publishes a prerelease only after all package jobs pass. It never uses the main branch's stable Minecraft release workflow.
