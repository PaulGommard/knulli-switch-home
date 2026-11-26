"""Reversible file-level changes. No formatting or firmware image modification."""
from pathlib import Path, PurePosixPath
import datetime, hashlib, json, os, shutil, uuid, xml.etree.ElementTree as ET

class InstallError(Exception):
    pass

def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def safe_path(root,relative):
    rel=PurePosixPath(str(relative).replace('\\','/'))
    if rel.is_absolute() or not rel.parts or '..' in rel.parts or any(':' in p or '\x00' in p for p in rel.parts):
        raise InstallError('Chemin de fichier refusé.')
    root=Path(root).resolve();candidate=root.joinpath(*rel.parts)
    if not candidate.resolve().is_relative_to(root):raise InstallError('Lien vers un fichier extérieur à la carte refusé.')
    current=candidate
    while current!=root:
        if current.is_symlink():raise InstallError('Les liens symboliques ne sont pas modifiés.')
        current=current.parent
    return candidate

def atomic_write(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name('.'+path.name+'.ksh-'+uuid.uuid4().hex)
    try:
        with tmp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if tmp.exists():tmp.unlink()

def xml_bytes(root):
    ET.indent(root,space='  ')
    return ET.tostring(root,encoding='utf-8',xml_declaration=True)+b'\n'

def default_backup_root():
    return Path.home()/'Documents'/'KNULLI Switch Home'/'Backups'

class Transaction:
    def __init__(self,card,kind,identity,backup_root=None):
        self.card=Path(card).resolve();self.kind=kind;self.identity=identity
        base=Path(backup_root or default_backup_root()).resolve()
        if base.is_relative_to(self.card):raise InstallError('La sauvegarde doit être sur l’ordinateur, pas sur cette carte.')
        stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]
        self.backup=base/(kind+'-'+stamp)
        self.backup.mkdir(parents=True)
        self.entries=[]
        self.report={'schema':1,'kind':kind,'identity':identity,'status':'preparing','entries':self.entries}
        self._save()
    def _save(self):atomic_write(self.backup/'transaction.json',(json.dumps(self.report,indent=2,ensure_ascii=False)+'\n').encode())
    def write(self,relative,data,restore=None):
        target=safe_path(self.card,relative)
        old=target.read_bytes() if target.exists() else None
        if old==data:return
        entry={'path':relative,'before_sha256':hashlib.sha256(old).hexdigest() if old is not None else None,'after_sha256':hashlib.sha256(data).hexdigest(),'restore':restore}
        if old is not None:atomic_write(safe_path(self.backup/'files',relative),old)
        self.entries.append(entry);self._save()
        atomic_write(target,data)
        if digest(target)!=entry['after_sha256']:raise InstallError('La relecture du fichier copié ne correspond pas : '+relative)
    def verify(self):
        for e in self.entries:
            if digest(safe_path(self.card,e['path']))!=e['after_sha256']:raise InstallError('Copie invalide après remontage : '+e['path'])
    def finish(self):
        self.report['status']='installed';self._save();return str(self.backup)
    def rollback(self):
        errors=[]
        for e in reversed(self.entries):
            try:
                target=safe_path(self.card,e['path'])
                if e['before_sha256'] is None:
                    if target.exists():target.unlink()
                else:atomic_write(target,safe_path(self.backup/'files',e['path']).read_bytes())
            except OSError as exc:errors.append(str(exc))
        self.report['status']='rollback_failed' if errors else 'rolled_back';self.report['errors']=errors;self._save()
        if errors:raise InstallError('Restauration incomplète. Conserver la sauvegarde : '+str(self.backup))

def restore_transaction(card,backup,identity,backup_root=None,verify=None):
    card=Path(card).resolve();backup=Path(backup).resolve();report=json.loads((backup/'transaction.json').read_text(encoding='utf-8'))
    if report['identity']!=identity:raise InstallError('Cette sauvegarde appartient à une autre carte.')
    if report['status']!='installed':raise InstallError('Cette opération n’est pas une installation active.')
    plan=[]
    # Preflight every file before changing anything. Merge XML fields to retain later play statistics.
    for e in reversed(report['entries']):
        target=safe_path(card,e['path']);old=safe_path(backup/'files',e['path'])
        original=old.read_bytes() if e['before_sha256'] is not None else None
        if original is not None and hashlib.sha256(original).hexdigest()!=e['before_sha256']:raise InstallError('Sauvegarde altérée : '+e['path'])
        current=target.read_bytes() if target.exists() else None
        if current is None:
            if original is not None:raise InstallError('Fichier actuel manquant : '+e['path'])
            continue
        policy=e.get('restore')
        if policy and policy['type']=='settings':
            tree=ET.fromstring(current)
            for name,values in policy['keys'].items():
                matches=[n for n in tree if n.get('name')==name]
                if len(matches)!=1 or matches[0].get('value')!=values['installed']:raise InstallError('Réglage modifié depuis l’installation : '+name)
                tree.remove(matches[0])
                if values['before'] is not None:tree.append(ET.fromstring(values['before']))
            if e['before_sha256'] is None and not len(tree):plan.append((e['path'],None))
            else:plan.append((e['path'],xml_bytes(tree)))
        elif policy and policy['type']=='game':
            tree=ET.fromstring(current)
            games=[g for g in tree.findall('game') if g.findtext('path')==policy['game_path']]
            if len(games)!=1:raise InstallError('Entrée du jeu modifiée depuis la sauvegarde.')
            game=games[0]
            for field,values in policy['fields'].items():
                node=game.find(field)
                if node is None or node.text!=values['installed']:raise InstallError('Métadonnée modifiée depuis l’installation : '+field)
                game.remove(node)
                if values['before'] is not None:ET.SubElement(game,field).text=values['before']
            plan.append((e['path'],xml_bytes(tree)))
        else:
            if hashlib.sha256(current).hexdigest()!=e['after_sha256']:raise InstallError('Fichier modifié depuis l’installation : '+e['path'])
            plan.append((e['path'],original))
    undo=Transaction(card,'restore',identity,backup_root)
    removed=[]
    try:
        for relative,data in plan:
            target=safe_path(card,relative)
            if data is None:
                # Journal deletions as well, so a failure can restore the previous installed state.
                old=target.read_bytes();entry={'path':relative,'before_sha256':hashlib.sha256(old).hexdigest(),'after_sha256':None,'restore':None}
                atomic_write(safe_path(undo.backup/'files',relative),old);undo.entries.append(entry);undo._save();target.unlink();removed.append(relative)
            else:undo.write(relative,data)

        if verify:verify()
        undo.report['status']='restored';undo._save();report['status']='restored';atomic_write(backup/'transaction.json',(json.dumps(report,indent=2)+'\n').encode())
        return str(undo.backup)
    except Exception:
        undo.rollback();raise
