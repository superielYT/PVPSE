"""Guard the shipped JAR against accidentally forcing optional Minecraft textures."""
from pathlib import Path
from zipfile import ZipFile
version = next(line.split('=', 1)[1] for line in Path('gradle.properties').read_text().splitlines() if line.startswith('mod_version='))
with ZipFile(Path('build/libs') / f'PVPSE-{version}.jar') as jar:
    names = set(jar.namelist())
    assert not any(n.startswith(('assets/minecraft/', 'assets/pvpse/')) and not n.endswith('/') for n in names), 'Optional visuals leaked into mandatory mod resources'
    for path in ('pack.mcmeta', 'pack.png', 'assets/minecraft/textures/item/mace.png', 'assets/minecraft/items/mace.json', 'assets/pvpse/models/item/low_shield.json'):
        assert 'resourcepacks/ignite/' + path in names, path
    assert 'assets/pvp_hud_client/lang/en_us.json' in names
    assert 'assets/pvp_hud_client/icon.png' in names
print('Optional Ignite pack is self-contained; mandatory client resources remain available.')
