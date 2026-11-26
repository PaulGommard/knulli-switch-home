from pathlib import Path
import json, shutil, tempfile, xml.etree.ElementTree as ET
from switchhome.platforms import Volume
from switchhome.core import InstallError
from switchhome.installer import Installer
ROOT=Path(__file__).resolve().parents[1]
class FakePlatform:
    system='fixture'
    def __init__(self):self.volumes={};self.verifications=0;self.fail_at=None
    def add(self,path,id='different-card-id',label='JEUX'):
        volume=Volume(str(path.resolve()),id,'fixture-no-device',label,'exfat',True,True,'fixture');self.volumes[str(path.resolve())]=volume;return volume
    def identify(self,path):return self.volumes[str(Path(path).resolve())]
    def check(self,v):
        fresh=self.identify(v.mount)
        if not fresh.external or not fresh.writable or fresh.identity!=v.identity:raise InstallError('Card changed')
        return fresh
    def candidates(self):return list(self.volumes.values())
    def verify(self,v,log):
        self.verifications+=1;self.check(v)
        if self.fail_at==self.verifications:raise InstallError('injected filesystem verification failure')
    def eject(self,v):self.check(v);return True

def fixture(base):
    card=Path(base)/'JEUX';card.mkdir();(card/'roms/snes').mkdir(parents=True);(card/'saves').mkdir()
    (card/'roms/snes/Chrono Trigger (USA).sfc').write_bytes(b'empty test fixture, not a ROM')
    (card/'roms/snes/gamelist.xml').write_text('''<gameList><game><path>./Chrono Trigger (USA).sfc</path><name>Chrono Trigger</name><desc>Une description &amp; une autre ligne</desc><playcount>7</playcount><lastplayed>20261126T120000</lastplayed></game></gameList>''', encoding='utf-8')
    (card/'saves/game.srm').write_bytes(b'save fixture')
    p=card/'system/configs/emulationstation/es_settings.cfg';p.parent.mkdir(parents=True);p.write_text('<config><string name="ThemeSet" value="original"/><bool name="InvertButtons" value="true"/><int name="MusicVolume" value="66"/><string name="CollectionSystemsAuto" value="favorites"/></config>', encoding='utf-8')
    platform=FakePlatform();platform.add(card)
    return card,platform,Installer(ROOT,platform,Path(base)/'Backups')

def hashes(card):
    from switchhome.core import digest
    return {str(p.relative_to(card)):digest(p) for p in card.rglob('*') if p.is_file()}
