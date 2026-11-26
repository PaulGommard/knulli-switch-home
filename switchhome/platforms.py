"""Identify mounted removable media using native OS metadata, not fixed labels/UUIDs."""
from dataclasses import dataclass,asdict
from pathlib import Path
import ctypes, json, os, platform, plistlib, re, subprocess
from .core import InstallError

@dataclass
class Volume:
    mount: str
    identity: str
    device: str
    label: str
    fs: str
    external: bool
    writable: bool
    system: str
    def public(self):return asdict(self)

def run(args,**kwargs):
    try:return subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,**kwargs).stdout
    except (OSError,subprocess.CalledProcessError) as exc:raise InstallError('Le système n’a pas pu terminer le contrôle du volume. '+str(exc)) from exc

class Platform:
    def __init__(self):self.system=platform.system()
    def identify(self,path):
        path=Path(path).resolve()
        if self.system=='Darwin':
            i=plistlib.loads(run(['diskutil','info','-plist',str(path)]))
            if i.get('MountPoint')!=str(path):raise InstallError('Sélectionner la racine de la carte montée.')
            return Volume(str(path),i.get('VolumeUUID',''),i.get('ParentWholeDisk',''),i.get('VolumeName',''),i.get('FilesystemType',''),not i.get('Internal',True),i.get('Writable',False),'Darwin')
        if self.system=='Linux':
            tree=json.loads(run(['lsblk','-J','-o','PATH,TYPE,MOUNTPOINT,UUID,FSTYPE,RM,TRAN,PKNAME']))
            def find(nodes,parent=None):
                for n in nodes:
                    disk=parent if parent else n
                    if n.get('mountpoint')==str(path):
                        external=bool(disk.get('rm')) or disk.get('tran') in ('usb','mmc')
                        return Volume(str(path),n.get('uuid') or '',disk['path'],path.name,n.get('fstype') or '',external,os.access(path,os.W_OK),'Linux')
                    result=find(n.get('children',[]),disk)
                    if result:return result
            result=find(tree['blockdevices'])
            if not result:raise InstallError('Volume amovible monté introuvable.')
            return result
        if self.system=='Windows':
            drive=str(path).rstrip('\\/')
            if not re.fullmatch(r'[A-Za-z]:',drive):raise InstallError('Sélectionner la racine d’une lettre de lecteur.')
            letter=drive[0]
            script=f"[Console]::OutputEncoding=[System.Text.UTF8Encoding]::new(); $v=Get-Volume -DriveLetter '{letter}'; $p=Get-Partition -DriveLetter '{letter}'; $d=$p|Get-Disk; @{{mount='{letter}:\\';id=$v.UniqueId;device=$d.Number;label=$v.FileSystemLabel;fs=$v.FileSystem;external=($d.BusType -in @('USB','SD','MMC'));writable=(-not $d.IsReadOnly)}}|ConvertTo-Json -Compress"
            d=json.loads(run(['powershell','-NoProfile','-NonInteractive','-Command',script]).decode('utf-8-sig'))
            return Volume(str(path),d['id'],str(d['device']),d.get('label') or '',d['fs'],bool(d['external']),bool(d['writable']),'Windows')
        raise InstallError('Système de bureau non pris en charge.')
    def candidates(self):
        if self.system=='Darwin':roots=list(Path('/Volumes').glob('*'))
        elif self.system=='Windows':roots=[Path(chr(n)+':\\') for n in range(68,91) if ctypes.windll.kernel32.GetLogicalDrives() & (1<<(n-65))]
        else:
            roots=[]
            for base in ['/media','/run/media','/mnt']:
                root=Path(base)
                if root.exists():roots+=list(root.glob('*'))+list(root.glob('*/*'))
        found={}
        for p in roots:
            try:
                v=self.identify(p)
                if v.external and v.identity and v.writable:found[v.mount]=v
            except (InstallError,OSError,ValueError):continue
        return list(found.values())
    def check(self,volume):
        fresh=self.identify(volume.mount)
        if not fresh.external or not fresh.writable or not fresh.identity or fresh.identity!=volume.identity or fresh.device!=volume.device:
            raise InstallError('La carte a changé ou n’est pas un support externe accessible en écriture.')
        return fresh
    def verify(self,volume,log):
        self.check(volume)
        if self.system=='Darwin':
            log('Vérification du système de fichiers…')
            run(['diskutil','verifyVolume',volume.mount]);self.check(volume)
        elif self.system=='Windows':
            # Read-only CHKDSK: do not silently repair someone’s card.
            log('Vérification du système de fichiers…')
            run(['chkdsk',str(volume.mount).rstrip('\\/')]);self.check(volume)
        else:
            # A mounted filesystem must not be checked with fsck. Require it to be clean at mount.
            # The write/readback transaction still operates on Linux; no automatic unmount or repair.
            log('Carte externe vérifiée ; relecture des fichiers après copie prévue.')
        return True
    def eject(self,volume):
        self.check(volume)
        if self.system=='Darwin':run(['diskutil','eject','/dev/'+volume.device])
        elif self.system=='Linux':run(['udisksctl','unmount','-b',self._linux_partition(volume)])
        else:
            # Explorer’s normal eject UI handles card readers without forceful volume dismounts.
            raise InstallError('Utilise « Éjecter » dans l’Explorateur Windows après la fin de l’opération.')
    def _linux_partition(self,volume):
        table=json.loads(run(['findmnt','-J','-T',volume.mount,'-o','SOURCE,TARGET']))
        row=table['filesystems'][0]
        if row['target']!=volume.mount:raise InstallError('Point de montage inattendu.')
        return row['source']
