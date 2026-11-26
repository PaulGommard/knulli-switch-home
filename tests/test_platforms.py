import json,plistlib,unittest
from pathlib import Path
from unittest.mock import patch
from switchhome.platforms import Platform
class PlatformTests(unittest.TestCase):
    def test_macos_external_identity_not_label_based(self):
        p=Platform();p.system='Darwin';mount=str(Path('/tmp/card').resolve())
        data={'MountPoint':mount,'VolumeUUID':'new-card-uuid','ParentWholeDisk':'disk99','VolumeName':'MY GAMES','FilesystemType':'exfat','Internal':False,'Writable':True}
        with patch('switchhome.platforms.run',return_value=plistlib.dumps(data)):
            v=p.identify(mount);self.assertTrue(v.external);self.assertEqual(v.identity,'new-card-uuid')
    def test_macos_internal_flag_is_not_inferred_from_name(self):
        p=Platform();p.system='Darwin';mount=str(Path('/tmp/KNULLI').resolve())
        with patch('switchhome.platforms.run',return_value=plistlib.dumps({'MountPoint':mount,'Internal':True,'VolumeUUID':'internal','Writable':True})):
            self.assertFalse(p.identify(mount).external)
    def test_linux_usb_partition(self):
        p=Platform();p.system='Linux';mount=str(Path('/tmp/card').resolve())
        tree={'blockdevices':[{'path':'/dev/sdz','rm':True,'tran':'usb','children':[{'path':'/dev/sdz1','mountpoint':mount,'uuid':'u','fstype':'exfat'}]}]}
        with patch('switchhome.platforms.run',return_value=json.dumps(tree).encode()),patch('os.access',return_value=True):
            self.assertTrue(p.identify(mount).external)
    def test_linux_internal_drive_not_usb(self):
        p=Platform();p.system='Linux';mount=str(Path('/tmp/card').resolve())
        tree={'blockdevices':[{'path':'/dev/nvme0n1','rm':False,'tran':'nvme','children':[{'path':'/dev/nvme0n1p1','mountpoint':mount,'uuid':'u','fstype':'ext4'}]}]}
        with patch('switchhome.platforms.run',return_value=json.dumps(tree).encode()),patch('os.access',return_value=True):self.assertFalse(p.identify(mount).external)
