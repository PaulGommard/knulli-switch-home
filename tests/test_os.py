"""OS file-level workflow tested with a synthetic firmware, never a physical card."""
import hashlib,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch,MagicMock
from helpers import ROOT,FakePlatform,hashes
from switchhome.installer import Installer
from switchhome.core import InstallError
class OSTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();base=Path(self.tmp.name);self.card=base/'OS';(self.card/'boot').mkdir(parents=True)
        self.firmware=b'synthetic firmware fixture, no copyrighted firmware';(self.card/'boot/knulli').write_bytes(self.firmware)
        md5=hashlib.md5(self.firmware).hexdigest();(self.card/'boot/firmware.sig').write_text('rootfs.squashfs_md5='+md5, encoding='utf-8')
        (self.card/'boot/knulli.board').write_text('rg40xx-h', encoding='utf-8');(self.card/'knulli-boot.conf').write_text('sharedevice=ANYEXTERNAL', encoding='utf-8')
        self.platform=FakePlatform();self.platform.add(self.card,'os-test-id','KNULLI');self.installer=Installer(ROOT,self.platform,base/'Backups')
        self.original=b'\x7fELF original menu fixture';self.installer.payload.update(firmware_md5=md5,firmware_bytes=len(self.firmware),original_binary_sha256=hashlib.sha256(self.original).hexdigest())
    def tearDown(self):self.tmp.cleanup()
    def reader(self):
        file=MagicMock();file.is_file=True;file.read_bytes.return_value=self.original
        fs=MagicMock();fs.__enter__.return_value.select.return_value=file;return patch('PySquashfsImage.SquashFsImage.from_file',return_value=fs)
    def test_fresh_os_menu_installs_and_restores(self):
        before=hashes(self.card)
        with self.reader():result=self.installer.install_os(self.card)
        self.assertEqual((self.card/'switch-home/original/emulationstation').read_bytes(),self.original)
        self.assertEqual((self.card/'boot/knulli').read_bytes(),self.firmware)
        self.assertIn('mount --bind',(self.card/'boot-custom.sh').read_text(encoding='utf-8'))
        self.installer.restore(self.card,Path(result['backup']).name);self.assertEqual(hashes(self.card),before)
    def test_firmware_hash_mismatch_writes_nothing(self):
        (self.card/'boot/knulli').write_bytes(b'x'*len(self.firmware));before=hashes(self.card)
        with self.assertRaises(InstallError):self.installer.install_os(self.card)
        self.assertEqual(hashes(self.card),before)
    def test_existing_boot_hook_is_preserved(self):
        (self.card/'boot-custom.sh').write_text('existing customization', encoding='utf-8');before=hashes(self.card)
        with self.assertRaises(InstallError):self.installer.install_os(self.card)
        self.assertEqual(hashes(self.card),before)
    def test_original_menu_mismatch_writes_nothing(self):
        self.installer.payload['original_binary_sha256']='0'*64;before=hashes(self.card)
        with self.reader():
            with self.assertRaises(InstallError):self.installer.install_os(self.card)
        self.assertEqual(hashes(self.card),before)
    def test_post_copy_failure_rolls_back_activation(self):
        self.platform.fail_at=2;before=hashes(self.card)
        with self.reader():
            with self.assertRaises(InstallError):self.installer.install_os(self.card)
        self.assertEqual(hashes(self.card),before)
