"""Local browser assistant, bound to loopback. No remote service and no account required."""
from pathlib import Path
import argparse,base64,hashlib,hmac,json,os,secrets,sys,threading,time,traceback,urllib.parse,webbrowser
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from .core import InstallError,default_backup_root,safe_path
from .installer import Installer
from .artwork import Artwork,MAX_IMAGE

class Application:
    def __init__(self,root,installer=None):
        self.root=Path(root);self.token=secrets.token_urlsafe(32);self.lock=threading.Lock();self.logs=[]
        self.installer=installer or Installer(root,log=self.log);self.installer.log=self.log;self.art=Artwork(self.installer)
        self.job={'running':False,'operation':None,'result':None,'error':None};self.volumes={}
    def log(self,message):
        self.logs.append(str(message));self.logs=self.logs[-100:]
    def mounted(self):
        result=[];volumes={}
        for v in self.installer.platform.candidates():
            try:
                info=self.installer.inspect(v.mount)
                id=hashlib.sha256((v.mount+'\x00'+v.identity).encode()).hexdigest()[:24]
                volumes[id]=v;result.append({'id':id,'identity':v.identity,'mount':v.mount,'label':v.label,**{k:value for k,value in info.items() if k!='volume'}})
            except InstallError:continue
        self.volumes=volumes;return result
    def volume(self,id):
        v=self.volumes.get(id)
        if not v:raise InstallError('Relance la détection des cartes.')
        self.installer.platform.check(v);return v
    def state(self):
        return {'job':self.job,'logs':self.logs,'backups':self.installer.backups(),'backup_location':str(self.installer.backup_root or default_backup_root()),'version':'0.1.0-rc1','compatibility':{'board':self.installer.payload['board'],'firmware':self.installer.payload['firmware_name']}}
    def submit(self,operation,data):
        if not self.lock.acquire(blocking=False):raise InstallError('Une opération est déjà en cours.')
        try:
            v=self.volume(data.get('volume'));mount=v.mount
            if operation not in {'install-os','install-games','restore','download','import','reuse','title','prepare-art','eject'}:raise InstallError('Opération inconnue.')
        except Exception:self.lock.release();raise
        self.job={'running':True,'operation':operation,'result':None,'error':None};self.logs=[]
        def work():
            try:
                if operation=='install-os':result=self.installer.install_os(mount)
                elif operation=='install-games':result=self.installer.install_games(mount)
                elif operation=='restore':result=self.installer.restore(mount,data.get('backup',''))
                elif operation=='download':result=self.art.download(mount,data.get('game'),bool(data.get('rename')))
                elif operation=='prepare-art':
                    rows=self.art.scan(mount);done=0;failures=[]
                    for number,row in enumerate(rows,1):
                        self.log('Jaquettes : '+str(number)+' / '+str(len(rows))+' — '+row['name'])
                        try:
                            if row['square'] and row['square_field']!='boxart':self.art.reuse(mount,row['id']);done+=1
                            elif not row['square'] and row['can_download']:self.art.download(mount,row['id'],bool(data.get('rename')));done+=1
                        except InstallError as exc:failures.append({'name':row['name'],'reason':str(exc)})
                    result={'message':str(done)+' jaquette(s) préparée(s). '+(str(len(failures))+' source(s) indisponible(s) ; import manuel possible.' if failures else 'Les autres jeux restent utilisables avec leur tuile provisoire.'),'failures':failures}
                elif operation=='reuse':result=self.art.reuse(mount,data.get('game'),data.get('title'))
                elif operation=='title':result=self.art.title(mount,data.get('game'),data.get('title'))
                elif operation=='import':
                    try:image=base64.b64decode(data.get('image',''),validate=True)
                    except ValueError as exc:raise InstallError('Image importée invalide.') from exc
                    if len(image)>MAX_IMAGE:raise InstallError('Image trop grande.')
                    result=self.art.import_image(mount,data.get('game'),image,data.get('title'))
                else:self.installer.platform.eject(v);result={'message':'Carte éjectée. Tu peux la retirer.'}
                self.job.update(result=result)
            except Exception as exc:
                # No token, request body, image or private file content in logs.
                self.job['error']=str(exc) if isinstance(exc,(InstallError,OSError,ValueError)) else 'Erreur inattendue ; copie arrêtée. Consulte les sauvegardes locales.'
            finally:self.job['running']=False;self.lock.release()
        threading.Thread(target=work,daemon=False).start()
        return {'accepted':True}

def create_server(application,port=0):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def json(self,status,value):
            raw=json.dumps(value,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(raw)
        def host_ok(self):return self.headers.get('Host')=='127.0.0.1:'+str(self.server.server_port)
        def authenticated(self):return self.host_ok() and hmac.compare_digest(self.headers.get('X-KSH-Token',''),application.token)
        def do_GET(self):
            if not self.host_ok():return self.json(403,{'error':'Hôte refusé.'})
            path=urllib.parse.urlparse(self.path).path
            if path.startswith('/api/'):
                if not self.authenticated():return self.json(403,{'error':'Session locale requise.'})
                try:
                    if path=='/api/state':return self.json(200,application.state())
                    if path=='/api/volumes':return self.json(200,{'volumes':application.mounted()})
                    if path=='/api/games':
                        if application.job['running']:raise InstallError('Attends la fin de l’opération en cours.')
                        query=urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query);v=application.volume(query.get('volume',[''])[0]);return self.json(200,{'games':application.art.scan(v.mount)})
                    return self.json(404,{'error':'Route inconnue.'})
                except (InstallError,OSError,ValueError) as exc:return self.json(400,{'error':str(exc)})
            if path not in {'/','/app.js','/style.css'}:return self.json(404,{'error':'Introuvable.'})
            file=application.root/'ui'/('index.html' if path=='/' else path[1:]);raw=file.read_bytes()
            self.send_response(200);self.send_header('Content-Type',{'/':'text/html; charset=utf-8','/app.js':'text/javascript; charset=utf-8','/style.css':'text/css; charset=utf-8'}[path]);self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-store');self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' data: blob:; style-src 'self'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'");self.end_headers();self.wfile.write(raw)
        def do_POST(self):
            expected='http://127.0.0.1:'+str(self.server.server_port)
            if not self.authenticated() or self.headers.get('Origin')!=expected:return self.json(403,{'error':'Origine ou session refusée.'})
            if self.headers.get('Content-Type')!='application/json':return self.json(415,{'error':'JSON requis.'})
            try:
                size=int(self.headers.get('Content-Length','0'))
                if size<=0 or size>29*1024*1024:return self.json(413,{'error':'Requête trop grande.'})
                data=json.loads(self.rfile.read(size))
                if not isinstance(data,dict):raise InstallError('Requête invalide.')
                path=urllib.parse.urlparse(self.path).path
                if not path.startswith('/api/operation/'):return self.json(404,{'error':'Route inconnue.'})
                return self.json(202,application.submit(path.removeprefix('/api/operation/'),data))
            except (InstallError,OSError,ValueError) as exc:return self.json(400,{'error':str(exc)})
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler);server.daemon_threads=True;return server

def resource_root():
    root=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[1]))
    # macOS bundles link their data from Frameworks to Resources. Keep card
    # path protections strict by choosing the actual read-only data root.
    if sys.platform=='darwin' and root.name=='Frameworks' and (root.parent/'Resources/frontend/compatibility.json').is_file():
        return root.parent/'Resources'
    return root

def main():
    parser=argparse.ArgumentParser(description='KNULLI Switch Home — assistant local')
    parser.add_argument('--no-browser',action='store_true');parser.add_argument('--port',type=int,default=0);args=parser.parse_args()
    root=resource_root()
    application=Application(root);application.installer.validate_package();server=create_server(application,args.port)
    url='http://127.0.0.1:'+str(server.server_port)+'/#'+application.token
    print('KNULLI Switch Home : '+url,flush=True)
    if not args.no_browser:threading.Timer(.3,lambda:webbrowser.open(url)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()
