"""Square artwork import/catalogue download, preserving ROM paths and game metadata."""
from pathlib import Path
from io import BytesIO
import copy,hashlib,json,re,ssl,unicodedata,urllib.request,urllib.parse,xml.etree.ElementTree as ET
from .core import InstallError,Transaction,xml_bytes,safe_path
MAX_IMAGE=20*1024*1024
SYSTEM_EXTENSIONS={'gba':{'.gba'},'gb':{'.gb'},'gbc':{'.gbc'},'snes':{'.sfc','.smc'},'psx':{'.cue','.chd','.pbp','.m3u'},'n64':{'.z64','.n64','.v64'},'ports':{'.sh'},'nes':{'.nes'},'megadrive':{'.md','.gen','.smd'}}

def normalized(text):
    text=re.sub(r'\s*[\[(][^\])]*[\])]','',text or '')
    return ''.join(c for c in unicodedata.normalize('NFKD',text).casefold() if c.isalnum())

def encode_square(data):
    from PIL import Image,ImageOps,UnidentifiedImageError
    if len(data)>MAX_IMAGE:raise InstallError('L’image dépasse 20 Mo.')
    try:
        with Image.open(BytesIO(data)) as source:
            if source.width*source.height>25_000_000:raise InstallError('Image trop grande.')
            image=ImageOps.exif_transpose(source)
            if image.width!=image.height:raise InstallError('Cette image n’est pas carrée. Choisis une jaquette 1:1 ; aucun recadrage automatique n’est appliqué.')
            image=image.convert('RGBA');image.thumbnail((512,512),Image.Resampling.LANCZOS);out=BytesIO();image.save(out,'PNG');return out.getvalue()
    except (UnidentifiedImageError,OSError,Image.DecompressionBombError) as exc:raise InstallError('Image illisible ou non prise en charge.') from exc

def semantic_except(game,fields):
    clone=copy.deepcopy(game)
    for name in fields:
        for n in clone.findall(name):clone.remove(n)
    return ET.tostring(clone,encoding='unicode')

class Artwork:
    def __init__(self,installer):
        self.installer=installer;self.root=installer.root;self.cache={}
        self.catalogue=json.loads((self.root/'catalogue.json').read_text(encoding='utf-8'))['games']
    def scan(self,mount):
        info=self.installer.inspect(mount)
        if info['role']!='games':raise InstallError('Sélectionner la carte de jeux.')
        card=Path(mount).resolve();results=[];self.cache={}
        for folder in sorted((card/'roms').iterdir()):
            if not folder.is_dir() or folder.is_symlink():continue
            file=folder/'gamelist.xml'
            if file.is_file():
                try:tree=ET.parse(file).getroot()
                except ET.ParseError:continue
            else:
                tree=ET.Element('gameList')
                for f in sorted(folder.iterdir()):
                    if f.is_file() and f.suffix.lower() in SYSTEM_EXTENSIONS.get(folder.name,set()) and not f.name.startswith('.'):
                        g=ET.SubElement(tree,'game');ET.SubElement(g,'path').text='./'+f.name;ET.SubElement(g,'name').text=f.stem
            for game in tree.findall('game'):
                rom=game.findtext('path') or '';name=game.findtext('name') or Path(rom).stem
                if game.findtext('hidden')=='true' or game.findtext('nogame')=='true' or not rom:continue
                try:rom_path=safe_path(folder,rom.removeprefix('./'))
                except InstallError:continue
                if not rom_path.is_file():continue
                key=hashlib.sha256((folder.name+'\x00'+rom).encode()).hexdigest()[:24]
                candidates={normalized(name),normalized(Path(rom).stem)}
                matches=[e for e in self.catalogue if e['system']==folder.name and any(normalized(a) in candidates for a in e['aliases'])]
                matched=matches[0] if len(matches)==1 else None
                existing=None
                for field in ['boxart','image','thumbnail']:
                    value=game.findtext(field)
                    if not value:continue
                    try:
                        p=safe_path(folder,value.removeprefix('./'))
                        from PIL import Image
                        with Image.open(p) as im:
                            if im.width==im.height and im.width>0:existing=field;break
                    except (OSError,ValueError,InstallError):continue
                row={'id':key,'name':name,'system':folder.name,'square':bool(existing),'square_field':existing,'catalogue_match':bool(matched),'suggested_title':matched['title'] if matched else None,'can_download':bool(matched and matched['art']['width']==matched['art']['height']),'search_url':'https://www.steamgriddb.com/search/grids?term='+urllib.parse.quote(matched['title'] if matched else name)}
                results.append(row);self.cache[key]={'mount':str(card),'identity':info['volume']['identity'],'xml':file.relative_to(card).as_posix(),'rom':rom,'match':matched,'square_field':existing,'name':name}
        return results
    def _entry(self,mount,key):
        entry=self.cache.get(key)
        if not entry or str(Path(mount).resolve())!=entry['mount']:raise InstallError('Relance l’analyse des jeux.')
        volume=self.installer._volume(mount)
        if volume.identity!=entry['identity']:raise InstallError('La carte a changé depuis l’analyse.')
        return entry,volume
    def _edit(self,mount,key,image=None,title=None,reuse=False,credit=None):
        entry,volume=self._entry(mount,key);card=Path(volume.mount);xml=safe_path(card,entry['xml']);folder=xml.parent
        tree=ET.fromstring(xml.read_bytes()) if xml.exists() else ET.Element('gameList')
        games=[g for g in tree.findall('game') if g.findtext('path')==entry['rom']]
        if len(games)>1:raise InstallError('Entrée dupliquée ; aucune modification.')
        if not games:
            g=ET.SubElement(tree,'game');ET.SubElement(g,'path').text=entry['rom'];ET.SubElement(g,'name').text=entry['name']
        else:g=games[0]
        before=semantic_except(g,{'boxart','name'});fields={};image_path=None
        if image is not None:
            image=encode_square(image);image_path='roms/'+folder.name+'/images/switch-home/'+hashlib.sha256(image).hexdigest()[:24]+'.png'
            value='./images/switch-home/'+Path(image_path).name;node=g.find('boxart');fields['boxart']={'before':node.text if node is not None else None,'installed':value}
            if node is None:node=ET.SubElement(g,'boxart')
            node.text=value
        elif reuse:
            source=g.find(entry['square_field']) if entry['square_field'] else None
            if source is None:raise InstallError('Image carrée locale introuvable.')
            value=source.text;node=g.find('boxart');fields['boxart']={'before':node.text if node is not None else None,'installed':value}
            if node is None:node=ET.SubElement(g,'boxart')
            node.text=value
        if title is not None:
            title=title.strip()
            if not title or len(title)>200:raise InstallError('Titre vide ou trop long.')
            node=g.find('name');fields['name']={'before':node.text if node is not None else None,'installed':title}
            if node is None:node=ET.SubElement(g,'name')
            node.text=title
        if not fields:raise InstallError('Aucun changement sélectionné.')
        if semantic_except(g,{'boxart','name'})!=before:raise InstallError('Métadonnées protégées modifiées.')
        self.installer.platform.verify(volume,self.installer.log)
        tx=Transaction(card,'art',volume.identity,self.installer.backup_root)
        try:
            if image_path:
                target=safe_path(card,image_path)
                if not target.exists():tx.write(image_path,image)
            tx.write(entry['xml'],xml_bytes(tree),{'type':'game','game_path':entry['rom'],'fields':fields})
            if credit:
                credits='system/switch-home/artwork-credits/'+key+'.json'
                tx.write(credits,(json.dumps(credit,ensure_ascii=False,indent=2)+'\n').encode())
            result=self.installer._check_and_finish(tx,volume)
            return {'backup':result,'message':'Jaquette et titre enregistrés ; chemins et statistiques conservés.'}
        except Exception:tx.rollback();raise
    def import_image(self,mount,key,data,title=None):return self._edit(mount,key,image=data,title=title,credit={'provider':'personal-import','note':'Imported by the card owner; original image remains with its owner.'})
    def reuse(self,mount,key,title=None):return self._edit(mount,key,title=title,reuse=True)
    def title(self,mount,key,title):return self._edit(mount,key,title=title)
    def download(self,mount,key,rename=False):
        entry,volume=self._entry(mount,key);match=entry['match']
        if not match:raise InstallError('Aucune correspondance sûre ; importe une image ou choisis un titre.')
        art=match['art'];url=art['url'];parts=urllib.parse.urlparse(url)
        allowed={'cdn2.steamgriddb.com','cdn.steamgriddb.com','cdn.jsdelivr.net','raw.githubusercontent.com'}
        if parts.scheme!='https' or parts.hostname not in allowed:raise InstallError('Source de jaquette non autorisée.')
        request=urllib.request.Request(url,headers={'User-Agent':'KNULLI-Switch-Home/0.1 (+https://github.com/PaulGommard/knulli-switch-home)'})
        self.installer.log('Téléchargement de la jaquette : '+match['title'])
        try:
            import certifi
            with urllib.request.urlopen(request,timeout=25,context=ssl.create_default_context(cafile=certifi.where())) as response:
                final=urllib.parse.urlparse(response.url)
                if final.scheme!='https' or final.hostname not in allowed:raise InstallError('Redirection vers une source inconnue.')
                data=response.read(MAX_IMAGE+1)
        except (OSError,ValueError) as exc:raise InstallError('La source ne répond pas ; tu peux importer une image manuellement.') from exc
        if hashlib.sha256(data).hexdigest()!=art['sha256']:raise InstallError('L’image distante a changé ; utilise l’import manuel pour la vérifier.')
        return self._edit(mount,key,image=data,title=match['title'] if rename else None,credit={'provider':art['provider'],'source_url':url,'credit':art.get('credit'),'source_sha256':art['sha256']})
