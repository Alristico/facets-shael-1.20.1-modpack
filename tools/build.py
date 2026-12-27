"""Run from the playable profile with Python 3.11+. Use --refresh after changing mods."""
from pathlib import Path
import json
import shutil
import subprocess
import re
import sys
import zipfile

root = Path(__file__).resolve().parents[1]
profile = json.loads((root / 'minecraftinstance.json').read_text(encoding='utf-8-sig'))
loader = profile['baseModLoader']
addons = profile['installedAddons']
jars = {p.name: p.stat().st_size for p in (root / 'mods').glob('*.jar')}
pinned = {}
for mod in addons:
    f = mod['installedFile']
    if (mod['categoryClassID'] != 6 or mod['exportDisabledReason'] or mod['isModified']
            or not mod['isEnabled'] or not f['isAvailable'] or not f['id'] or not mod['addonID']):
        raise ValueError('Review export metadata for ' + mod['name'])
    if jars.get(f['fileName']) != f['fileLength']:
        raise ValueError('Missing or changed file ' + f['fileName'])
    pinned[mod['addonID']] = f['id']
if len(pinned) != len(jars) or len(pinned) != len(addons):
    raise ValueError('Resolve duplicate or untracked mods first')

manifest_path = root / 'manifest.json'
manifest = json.loads(manifest_path.read_text())
if manifest['minecraft'] != {'version': loader['minecraftVersion'],
                             'modLoaders': [{'id': loader['name'], 'primary': True}]}:
    raise ValueError('Review Minecraft and Forge versions')
refs = [dict(projectID=k, fileID=v, required=True) for k,v in sorted(pinned.items())]
if '--refresh' in sys.argv:
    manifest['files'] = refs
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
if manifest['files'] != refs:
    raise ValueError('Review installed mods before refreshing the manifest')

# Read the same inclusion rules as Git, including new files before staging.
# Recheck tracked paths too, since adding an ignore rule doesn't untrack a file.
git = shutil.which('git') or r'C:\dev\git\cmd\git.exe'
def git_paths(*args, data=None):
    result = subprocess.run([git, *args], cwd=root, input=data, stdout=subprocess.PIPE)
    if result.returncode and not (args[0] == 'check-ignore' and result.returncode == 1):
        raise RuntimeError('Cannot determine release files using Git')
    return set(result.stdout.decode('utf-8').split('\0')) - {''}

roots = ['config', 'defaultconfigs', 'kubejs', 'scripts', 'datapacks']
paths = git_paths('ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', *roots)
ignored = git_paths('check-ignore', '--no-index', '-z', '--stdin',
                    data=('\0'.join(paths) + '\0').encode())
paths -= ignored
required = {'config/Mekanism/world.toml', 'config/thermal-common.toml',
            'config/blockswap/block_swap.json5', 'config/almostunified/unify.json',
            'kubejs/server_scripts/shael_metals.js', 'kubejs/server_scripts/shael_compat.js',
            'kubejs/data/kubejs/recipes/vanilla_chest.json'}
if required - paths:
    raise ValueError(f'Missing required overrides: {required - paths}')
private = re.compile(
    rb'(?i)\b[a-z]:[\\/]+(?:users|games|documents and settings)[\\/]|/home/[^/]+/|'
    rb'saves[\\/]+(?!<world name>)[^/\\\r\n]+[\\/]+serverconfig|[\w.+-]+@[\w.-]+\.[a-z]{2,}|'
    rb'\b[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}\b|'
    rb'discord(?:app)?\.com/api/webhooks/|-----BEGIN [A-Z ]*PRIVATE KEY|'
    rb'(?:access[_-]?token|api[_-]?key|password|client[_-]?secret)["\x27 ]*[:=]\s*["\x27]?[a-z0-9_-]{5,}')
# The source profile has a unique server ID and client preferences in this file.
# Only the reviewed gameplay sections are safe for redistribution.
draconic = 'config/brandon3055/DraconicEvolution.cfg'
paths.add(draconic)
payload = {}
for name in sorted(paths):
    path = root / ('tools/DraconicEvolution.cfg' if name == draconic else name)
    if path.resolve() != path or not path.is_file():
        raise ValueError('Review deleted or linked file ' + name)
    data = path.read_bytes()
    if private.search(data) or private.search(name.encode()):
        raise ValueError('Review potential private data in ' + name)
    if re.search(rb'allthemods staff|all the mods 9|\batm9\b|allthemods:', data, re.I):
        raise ValueError('Review provenance of ' + name)
    if name.endswith('.json'):
        # Some Forge mods use whole-line comments in otherwise standard JSON.
        source = data.decode('utf-8-sig')
        if name.startswith('config/'):
            source = re.sub(r'(?m)^[ \t]*//.*$', '', source)
        json.loads(source)
    payload['overrides/' + name] = data
payload['manifest.json'] = manifest_path.read_bytes()
folder = root / 'releases'
folder.mkdir(exist_ok=True)
version = manifest['version']
if not re.fullmatch(r'\d+\.\d+\.\d+', version):
    raise ValueError('Expected numeric release version')
archive = folder / f"Shael-{loader['minecraftVersion']}-{version}.zip"
temp = archive.with_suffix('.zip.tmp')
with zipfile.ZipFile(temp, 'w') as out:
    for name,data in sorted(payload.items()):
        out.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(temp) as check:
    if check.testzip() or set(check.namelist()) != set(payload):
        raise ValueError('Archive verification failed')
temp.replace(archive)
print(archive, len(refs), 'mods,', len(paths), 'overrides')
