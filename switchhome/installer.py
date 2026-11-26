from pathlib import Path
import hashlib,json,os,re,struct,xml.etree.ElementTree as ET
from .core import InstallError,Transaction,digest,xml_bytes,safe_path,restore_transaction
from .platforms import Platform
THEME_ID='es-theme-switch2-personal'
SETTING_VALUES={'ThemeSet':('string',THEME_ID),'GamelistViewStyle':('string','grid'),'CollectionSystemsAuto':('string','all'),'StartupSystem':('string','all'),'LastSystem':('string','all'),'StartupOnGameList':('bool','true'),'QuickSystemSelect':('bool','false'),'CollectionShowSystemInfo':('bool','false'),'DrawClock':('bool','true'),'ClockMode12':('bool','false'),'ShowBattery':('string','icon'),'ShowNetworkIndicator':('bool','true'),'EnableSounds':('bool','true'),'HiddenSystemsShowGames':('bool','true')}

class Installer:
    def __init__(self,root,platform=None,backup_root=None,log=None):
        self.root=Path(root);self.platform=platform or Platform();self.backup_root=backup_root;self.log=log or (lambda text:None)
        self.payload=json.loads((self.root/'frontend/compatibility.json').read_text(encoding='utf-8'))
    def validate_package(self):
        for rel,expected in self.payload['package_files'].items():
            if digest(safe_path(self.root,rel))!=expected:raise InstallError('Le paquet téléchargé est incomplet ou modifié : '+rel)
    def _volume(self,mount):
        v=self.platform.identify(mount);self.platform.check(v)
        if not v.external or not v.writable or not v.identity:raise InstallError('Sélectionner une carte externe accessible en écriture.')
        return v
    def inspect(self,mount):
        v=self._volume(mount);p=Path(v.mount)
        if (p/'boot/knulli.board').is_file():
            board=(p/'boot/knulli.board').read_text(encoding='utf-8').strip();sig=(p/'boot/firmware.sig').read_text(errors='replace', encoding='utf-8') if (p/'boot/firmware.sig').is_file() else ''
            compatible=board==self.payload['board'] and self.payload['firmware_md5'] in sig and (p/'boot/knulli').is_file() and (p/'boot/knulli').stat().st_size==self.payload['firmware_bytes']
            return {'volume':v.public(),'role':'os','compatible':compatible,'board':board,'firmware':self.payload['firmware_name'] if compatible else 'Version non validée','installed':(p/'switch-home/installed.json').is_file()}
        if (p/'roms').is_dir() and (p/'system').is_dir():return {'volume':v.public(),'role':'games','compatible':True,'installed':(p/'system/switch-home/installed.json').is_file()}
        return {'volume':v.public(),'role':'unknown','compatible':False}
    def _check_and_finish(self,tx,volume):
        if hasattr(os,'sync'):os.sync()
        self.platform.verify(volume,self.log);tx.verify();return tx.finish()
    def install_os(self,mount):
        self.validate_package();v=self._volume(mount);card=Path(v.mount);info=self.inspect(mount)
        if info['role']!='os' or not info['compatible']:raise InstallError('Cette carte OS ne correspond pas à la RG40XX H et à la version Scarab validée.')
        if (card/'boot-custom.sh').exists() or (card/'switch-home').exists():raise InstallError('Une personnalisation existe déjà. Restaure-la avant une nouvelle installation ; aucun fichier existant n’a été écrasé.')
        self.platform.verify(v,self.log)
        self.log('Vérification complète de l’image KNULLI…')
        image=card/'boot/knulli';stat=image.stat();h=hashlib.md5();read=0;next_report=128*1024*1024
        with image.open('rb') as f:
            for data in iter(lambda:f.read(8*1024*1024),b''):
                h.update(data);read+=len(data)
                if read>=next_report:self.log('Contrôle de KNULLI : '+str(round(read/stat.st_size*100))+' %');next_report+=128*1024*1024
        if h.hexdigest()!=self.payload['firmware_md5']:raise InstallError('L’image KNULLI ne correspond pas à la version validée. Aucune installation effectuée.')
        self.platform.check(v)
        self.log('Lecture du menu original depuis ta propre carte…')
        try:
            from PySquashfsImage import SquashFsImage
        except ImportError as exc:raise InstallError('Le lecteur SquashFS est manquant. Utiliser le paquet complet de l’assistant.') from exc
        with SquashFsImage.from_file(str(image)) as fs:
            file=fs.select('/usr/bin/emulationstation')
            if not file or not file.is_file:raise InstallError('Menu original introuvable dans KNULLI.')
            original=file.read_bytes()
        if hashlib.sha256(original).hexdigest()!=self.payload['original_binary_sha256']:raise InstallError('Le menu original n’est pas celui attendu.')
        before={n:digest(card/n) for n in ['boot/firmware.sig','boot/knulli.board','knulli-boot.conf']}
        tx=Transaction(card,'os',v.identity,self.backup_root)
        try:
            tx.write('switch-home/original/emulationstation',original)
            tx.write('switch-home/current/emulationstation',(self.root/'frontend/payload/emulationstation').read_bytes())
            tx.write('switch-home/launcher.sh',(self.root/'frontend/payload/launcher.sh').read_bytes())
            tx.write('switch-home/ENABLED',b'')
            tx.write('switch-home/installed.json',json.dumps({'app':'knulli-switch-home','version':self.payload['version'],'backup':str(tx.backup),'identity':v.identity}).encode())
            # Activate last, after both executables have been read back.
            tx.write('boot-custom.sh',(self.root/'frontend/payload/boot-custom.sh').read_bytes())
            if (image.stat().st_size,image.stat().st_mtime_ns)!=(stat.st_size,stat.st_mtime_ns) or any(digest(card/n)!=sha for n,sha in before.items()):raise InstallError('Un fichier protégé a changé.')
            return {'backup':self._check_and_finish(tx,v),'message':'Menu installé. Original conservé ; image KNULLI intacte.'}
        except Exception:tx.rollback();raise
    def install_games(self,mount):
        self.validate_package();v=self._volume(mount);card=Path(v.mount);info=self.inspect(mount)
        if info['role']!='games':raise InstallError('Sélectionner la carte de jeux déjà initialisée par KNULLI.')
        target=card/'themes'/THEME_ID
        if target.exists() or (card/'system/switch-home/installed.json').exists():raise InstallError('Switch Home est déjà présent. Utilise la restauration avant de le réinstaller.')
        self.platform.verify(v,self.log)
        settings=card/'system/configs/emulationstation/es_settings.cfg'
        tree=ET.fromstring(settings.read_bytes()) if settings.exists() else ET.Element('config')
        keys={};values=dict(SETTING_VALUES)
        existing_auto=next((n.get('value','') for n in tree if n.get('name')=='CollectionSystemsAuto'),'')
        auto=[x for x in existing_auto.split(',') if x]
        if 'all' not in auto:auto.append('all')
        values['CollectionSystemsAuto']=('string',','.join(auto))
        for name,(kind,value) in values.items():
            nodes=[n for n in tree if n.get('name')==name]
            if len(nodes)>1:raise InstallError('Réglage XML dupliqué : '+name)
            previous=ET.tostring(nodes[0],encoding='unicode') if nodes else None
            if nodes and nodes[0].get('value')==value:continue
            for node in nodes:tree.remove(node)
            ET.SubElement(tree,kind,{'name':name,'value':value});keys[name]={'before':previous,'installed':value}
        tx=Transaction(card,'games',v.identity,self.backup_root)
        try:
            source=self.root/'theme'/THEME_ID
            for f in sorted(source.rglob('*')):
                if f.is_file():tx.write('themes/'+THEME_ID+'/'+f.relative_to(source).as_posix(),f.read_bytes())
            tx.write('system/configs/emulationstation/es_settings.cfg',xml_bytes(tree),{'type':'settings','keys':keys})
            tx.write('system/switch-home/installed.json',json.dumps({'app':'knulli-switch-home','version':self.payload['version'],'backup':str(tx.backup),'identity':v.identity}).encode())
            return {'backup':self._check_and_finish(tx,v),'message':'Thème installé. Jeux, chemins et sauvegardes conservés.'}
        except Exception:tx.rollback();raise
    def backups(self):
        from .core import default_backup_root
        base=Path(self.backup_root or default_backup_root());results=[]
        for p in sorted(base.glob('*/transaction.json'),reverse=True):
            try:
                data=json.loads(p.read_text(encoding='utf-8'))
                if data['status']=='installed':results.append({'id':p.parent.name,'kind':data['kind'],'identity':data['identity'],'files':len(data['entries'])})
            except (OSError,ValueError,KeyError):continue
        return results
    def restore(self,mount,backup_id):
        from .core import default_backup_root
        if not re.fullmatch(r'[a-z]+-\d{8}-\d{6}-[a-f0-9]{8}',backup_id):raise InstallError('Sauvegarde inconnue.')
        v=self._volume(mount);self.platform.verify(v,self.log)
        result=restore_transaction(v.mount,Path(self.backup_root or default_backup_root())/backup_id,v.identity,self.backup_root,verify=lambda:self.platform.verify(v,self.log))
        return {'backup':result,'message':'Restauration terminée. Les statistiques de jeu récentes sont conservées.'}
