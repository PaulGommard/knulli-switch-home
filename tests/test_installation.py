import unittest,tempfile,json,xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch
from switchhome.core import InstallError,safe_path,Transaction,restore_transaction,digest
from switchhome.installer import THEME_ID
from helpers import fixture,hashes,ROOT
class InstallTests(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name);self.card,self.platform,self.installer=fixture(self.base)
    def tearDown(self):self.tmp.cleanup()
    def test_install_and_restore_preserves_user_settings_and_games(self):
        before=hashes(self.card);result=self.installer.install_games(self.card)
        self.assertTrue((self.card/'themes'/THEME_ID/'theme.xml').exists())
        settings=self.card/'system/configs/emulationstation/es_settings.cfg';tree=ET.parse(settings).getroot();values={n.get('name'):n.get('value') for n in tree}
        self.assertEqual(values['CollectionSystemsAuto'],'favorites,all');self.assertEqual(values['MusicVolume'],'66');self.assertEqual(values['InvertButtons'],'true')
        # A later unrelated setting and game statistics must survive uninstall.
        ET.SubElement(tree,'int',{'name':'MyLaterSetting','value':'9'});ET.ElementTree(tree).write(settings)
        game=self.card/'roms/snes/gamelist.xml';t=ET.parse(game);t.find('./game/playcount').text='21';t.write(game)
        self.installer.restore(self.card,Path(result['backup']).name)
        values={n.get('name'):n.get('value') for n in ET.parse(settings).getroot()}
        self.assertEqual(values['ThemeSet'],'original');self.assertEqual(values['CollectionSystemsAuto'],'favorites');self.assertEqual(values['MyLaterSetting'],'9')
        self.assertEqual(ET.parse(game).findtext('./game/playcount'),'21');self.assertFalse((self.card/'themes'/THEME_ID/'theme.xml').exists())
        self.assertEqual((self.card/'saves/game.srm').read_bytes(),b'save fixture')
    def test_verify_failure_rolls_back_all_changes(self):
        before=hashes(self.card);self.platform.fail_at=2
        with self.assertRaises(InstallError):self.installer.install_games(self.card)
        self.assertEqual(hashes(self.card),before)
    def test_injected_write_failure_restores_previous_files(self):
        from switchhome import core
        original=core.atomic_write;failed=False
        def fail(path,data):
            nonlocal failed
            original(path,data)
            if Path(path).is_relative_to(self.card.resolve()) and Path(path).name=='theme.xml' and not failed:failed=True;raise OSError('injected write failure')
        before=hashes(self.card)
        with patch('switchhome.core.atomic_write',side_effect=fail):
            with self.assertRaises(OSError):self.installer.install_games(self.card)
        self.assertTrue(failed);self.assertEqual(hashes(self.card),before)
    def test_existing_customization_not_overwritten(self):
        self.installer.install_games(self.card);before=hashes(self.card)
        with self.assertRaises(InstallError):self.installer.install_games(self.card)
        self.assertEqual(hashes(self.card),before)
    def test_changed_volume_identity_blocks_restore(self):
        result=self.installer.install_games(self.card);self.platform.identify(self.card).identity='other-card'
        with self.assertRaises(InstallError):self.installer.restore(self.card,Path(result['backup']).name)
    def test_changed_file_blocks_restore_before_any_write(self):
        result=self.installer.install_games(self.card);p=self.card/'themes'/THEME_ID/'theme.xml';p.write_text('user later change', encoding='utf-8');before=hashes(self.card)
        with self.assertRaises(InstallError):self.installer.restore(self.card,Path(result['backup']).name)
        self.assertEqual(before,hashes(self.card))
    def test_internal_disk_rejected(self):
        self.platform.identify(self.card).external=False
        with self.assertRaises(InstallError):self.installer.install_games(self.card)
    def test_traversal_and_symlink_rejected(self):
        for value in ['../secret','/tmp/secret','C:\\secret','x/../../secret']:
            with self.assertRaises(InstallError):safe_path(self.card,value)
        try:(self.card/'escape').symlink_to(self.base,target_is_directory=True)
        except OSError:return
        with self.assertRaises(InstallError):safe_path(self.card,'escape/secret')
    def test_restore_failure_rolls_back_restoration(self):
        result=self.installer.install_games(self.card);before=hashes(self.card);self.platform.fail_at=self.platform.verifications+2
        with self.assertRaises(InstallError):self.installer.restore(self.card,Path(result['backup']).name)
        self.assertEqual(hashes(self.card),before)
    def test_backup_cannot_be_on_target_card(self):
        with self.assertRaises(InstallError):Transaction(self.card,'test','id',self.card/'Backups')
