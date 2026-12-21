# PVPSE Desktop 0.3 Preview

Native Windows NSIS EXE and macOS DMG/APP builds. The homepage adds Sunset, End and Midnight landscapes; a local, rotatable Minecraft skin preview and wave; original Ember mascot; optional sounds with volume; reduced-motion/quiet controls; draggable HUD/crosshair and actual Ignite-texture previews; clickable update cards.

The mod library has search, required/performance/favorite filters, favorites and persisted mod selections. Choices add mods; they never remove existing mods. Presets and installation safety from 0.2 remain available.

Minecraft Java 26.1.2 must already be installed. The app installs pinned Fabric Loader 0.19.3 using the embedded, SHA-256-verified official Fabric installer, and checks its resulting profile. Java must be in PATH for this operation. PVPSE and Fabric API are embedded; optional Sodium/Lithium/FerriteCore/ImmediatelyFast downloads retain pinned SHA-512 validation.

Choose an existing Minecraft-launcher application to open from the homepage. It still handles authentication and game launch. Own Microsoft login is disabled because PVPSE has no Microsoft application/client ID yet. No borrowed app ID or offline authentication bypass is used. Local skin PNGs are previews, not account skin changes. A full automatic Minecraft installer and direct authenticated game start remain incomplete.

Presentation settings and local skin are stored in the user's app data, with serialized atomic settings writes. No password or authentication token is stored. The sandboxed renderer only receives narrow IPC methods, and downloads/launch commands remain in the main process.

CI runs core tests, the real official Fabric installer in a temporary instance, and native UI smoke tests (search, theme, skin rig and disabled-login state) before building packages for Windows x64, macOS Apple Silicon and macOS Intel. Native screenshots are retained as CI artifacts. Manual testing and gameplay with the complete optional modset remain pending. Packages are unsigned/not notarized.

Development: npm ci; node scripts/prepare.cjs; npm test; npm start.
Build on the relevant OS with npm run dist -- --win --x64 / --mac --arm64 / --mac --x64. Assets are restored from source .b64 files in CI. The normal stable Minecraft release workflow is unchanged.
