import unittest,tempfile,json,xml.etree.ElementTree as ET
from pathlib import Path
from io import BytesIO
from unittest.mock import patch
from PIL import Image
from helpers import fixture,hashes
from switchhome.artwork import Artwork,encode_square
from switchhome.core import InstallError

def image_bytes(size=(600,600),color='navy'):
    out=BytesIO();Image.new('RGB',size,color).save(out,'PNG');return out.getvalue()
class ArtTests(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name);self.card,self.platform,self.installer=fixture(self.base);self.art=Artwork(self.installer);self.games=self.art.scan(self.card);self.key=self.games[0]['id']
    def tearDown(self):self.tmp.cleanup()
    def test_catalogue_match_without_rom_upload(self):
        self.assertEqual(self.games[0]['suggested_title'],'Chrono Trigger');self.assertTrue(self.games[0]['can_download'])
    def test_import_and_restore_merge_preserves_later_stats(self):
        result=self.art.import_image(self.card,self.key,image_bytes(),title='Chrono Trigger')
        xml=self.card/'roms/snes/gamelist.xml';t=ET.parse(xml);game=t.find('game');self.assertEqual(game.findtext('path'),'./Chrono Trigger (USA).sfc');self.assertEqual(game.findtext('playcount'),'7')
        self.assertEqual(game.findtext('desc'),'Une description & une autre ligne')
        p=self.card/'roms/snes'/game.findtext('boxart');
        with Image.open(p) as im:self.assertEqual(im.size,(512,512))
        game.find('playcount').text='99';t.write(xml)
        self.installer.restore(self.card,Path(result['backup']).name)
        t=ET.parse(xml);self.assertEqual(t.findtext('./game/playcount'),'99');self.assertIsNone(t.find('./game/boxart'));self.assertFalse(p.exists())
    def test_non_square_rejected_without_writing(self):
        before=hashes(self.card)
        with self.assertRaises(InstallError):self.art.import_image(self.card,self.key,image_bytes((600,900)))
        self.assertEqual(hashes(self.card),before)
    def test_invalid_image_rejected(self):
        with self.assertRaises(InstallError):encode_square(b'not an image')
    def test_download_changed_source_stops(self):
        class Response:
            url=self.art.cache[self.key]['match']['art']['url']
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self,*args):return image_bytes()
        before=hashes(self.card)
        with patch('urllib.request.urlopen',return_value=Response()):
            with self.assertRaises(InstallError):self.art.download(self.card,self.key)
        self.assertEqual(hashes(self.card),before)
    def test_title_only_does_not_change_path_or_other_metadata(self):
        self.art.title(self.card,self.key,'Titre personnel')
        g=ET.parse(self.card/'roms/snes/gamelist.xml').find('game');self.assertEqual(g.findtext('name'),'Titre personnel');self.assertEqual(g.findtext('path'),'./Chrono Trigger (USA).sfc');self.assertEqual(g.findtext('lastplayed'),'20261126T120000')
    def test_scan_existing_square_reuse(self):
        xml=self.card/'roms/snes/gamelist.xml';t=ET.parse(xml);ET.SubElement(t.find('game'),'image').text='./image.png';t.write(xml);(self.card/'roms/snes/image.png').write_bytes(image_bytes())
        games=self.art.scan(self.card);self.assertTrue(games[0]['square']);self.art.reuse(self.card,self.key)
        self.assertEqual(ET.parse(xml).findtext('./game/boxart'),'./image.png')
    def test_unlisted_rom_gets_entry_without_renaming_file(self):
        xml=self.card/'roms/snes/gamelist.xml';xml.unlink();games=self.art.scan(self.card);self.assertEqual(len(games),1);self.art.import_image(self.card,games[0]['id'],image_bytes());self.assertTrue(xml.exists());self.assertTrue((self.card/'roms/snes/Chrono Trigger (USA).sfc').exists())
