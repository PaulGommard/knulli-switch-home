"""Audit this publication copy against a strict tracked-file allowlist and its payload hashes."""
from pathlib import Path
import hashlib,json,re,struct,subprocess,sys,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from switchhome.installer import Installer
from switchhome.core import InstallError
ALLOWED={'AGENTS.md','README.md','README.en.md','LICENSE','THIRD_PARTY.md','CONTRIBUTING.md','CHANGELOG.md','catalogue.json','launch.py','requirements.txt','requirements-dev.txt','.gitignore','.gitattributes','Start.command','Start.bat','Start.sh'}
PREFIXES=('switchhome/','scripts/','tests/','ui/','theme/','frontend/','licenses/','docs/','.github/')
FORBIDDEN_EXT={'.gba','.gb','.gbc','.sfc','.smc','.cue','.bin','.chd','.z64','.n64','.v64','.otr','.o2r','.mpq','.srm','.sav','.state'}
FORBIDDEN_TEXT=['/Users/pologogo','D29A39DD-347F','E5BB4EE7-5896','FBFA25B7-7A77','agerius','AAK00549','PortMaster.sh /Users']
def check():
    Installer(ROOT).validate_package()
    meta=json.loads((ROOT/'frontend/compatibility.json').read_text(encoding='utf-8'))
    patch=ROOT/'frontend/patches/switch-home-v7.patch'
    if hashlib.sha256(patch.read_bytes()).hexdigest()!=meta['source_patch_sha256']:raise InstallError('Patch hash mismatch')
    binary=(ROOT/'frontend/payload/emulationstation').read_bytes()
    if binary[:4]!=b'\x7fELF' or struct.unpack_from('<H',binary,18)[0]!=183:raise InstallError('Expected AArch64 ELF')
    for folder in ['theme/es-theme-switch2-personal']:
        base=ROOT/folder
        for xml in base.glob('*.xml'):
            tree=ET.parse(xml)
            for p in tree.iter():
                if p.tag in {'path','fontPath','scrollSound','gameImage','folderImage','backgroundImage','networkIcon','incharge','full','at75','at50','at25','empty'} and (p.text or '').startswith('./'):
                    target=(base/p.text).resolve()
                    if not target.is_relative_to(base.resolve()) or not target.is_file():raise InstallError('Missing theme asset: '+str(p.text))
    # Inspect tracked files and new files that Git would include, respecting build ignores.
    indexed=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\x00')
    files=[ROOT/p for p in sorted(set(indexed)) if p]
    for file in files:
        rel=file.relative_to(ROOT).as_posix()
        if rel not in ALLOWED and not rel.startswith(PREFIXES):raise InstallError('Unexpected public file: '+rel)
        if file.suffix.lower() in FORBIDDEN_EXT or any(x in rel.lower() for x in ['backup','gamelist.xml','profile-mario','boot-switch','sound-sources']):raise InstallError('Private/game material detected: '+rel)
        if file.stat().st_size<2_000_000 and file.suffix.lower() not in {'.png','.ttf','.wav','.icns'}:
            text=file.read_text(errors='ignore', encoding='utf-8')
            # This audit file deliberately lists forbidden signatures.
            if rel!='scripts/check_public.py':
                for value in FORBIDDEN_TEXT:
                    if value.lower() in text.lower():raise InstallError('Private signature in '+rel)
            if re.search(r'gh[pousr]_[A-Za-z0-9]{25,}',text):raise InstallError('Possible GitHub token in '+rel)
    print('Public package audit passed:',len(files),'files; no ROMs, saves, private card IDs or personal paths.')
if __name__=='__main__':check()
