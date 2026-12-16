"""Expose disposable game-test screenshots to reviewers in bounded log chunks."""
import base64
from pathlib import Path
root = Path("build/run/clientGameTest/screenshots")
for name in ("pvpse-pack-toggle-off-settings", "pvpse-pack-vanilla-off", "pvpse-pack-builtin-on", "pvpse-pearl-preview-pro", "pvpse-bow-preview-pro", "pvpse-extra-preview-settings", "pvpse-extra-warning-settings", "pvpse-low-supplies", "pvpse-potion-expiry", "pvpse-native-hud-on", "pvpse-native-hud-off", "pvpse-gameplay-cooldowns", "pvpse-frametime-live", "pvpse-editor-pro", "pvpse-clean-items", "pvpse-clean-fps", "pvpse-performance-comparison", "pvpse-radiant-ores-dark", "pvpse-radiant-terrain", "pvpse-radiant-weapon-variants", "pvpse-radiant-menu", "pvpse-radiant-settings"):
    matches = sorted(root.glob("*_" + name + ".png"))
    if not matches:
        continue
    encoded = base64.b64encode(matches[-1].read_bytes()).decode("ascii")
    for offset in range(0, len(encoded), 8000):
        print("PVPSE_REVIEW|" + name + "|" + str(offset) + "|" + encoded[offset:offset + 8000])
