import unittest,tempfile,threading,urllib.request,urllib.error,json,time
from unittest.mock import patch
from switchhome.core import InstallError
from pathlib import Path
from helpers import ROOT,fixture
from switchhome.app import Application,create_server,resource_root
class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.card,self.platform,self.installer=fixture(Path(self.tmp.name));self.app=Application(ROOT,self.installer);self.server=create_server(self.app);self.thread=threading.Thread(target=self.server.serve_forever);self.thread.start();self.base='http://127.0.0.1:'+str(self.server.server_port)
    def tearDown(self):self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()
    def request(self,path,body=None,token=True,origin=None,host=None):
        headers={}
        if token:headers['X-KSH-Token']=self.app.token
        if origin:headers['Origin']=origin
        if host:headers['Host']=host
        data=json.dumps(body).encode() if body is not None else None
        if data:headers['Content-Type']='application/json'
        try:
            with urllib.request.urlopen(urllib.request.Request(self.base+path,data=data,headers=headers)) as r:return r.status,r.read()
        except urllib.error.HTTPError as e:return e.code,e.read()
    def test_ui_and_protected_api(self):
        self.assertEqual(self.request('/')[0],200);self.assertEqual(self.request('/api/state',token=False)[0],403);self.assertEqual(self.request('/api/state')[0],200)
    def test_rejects_cross_origin_post_and_rebinding(self):
        self.assertEqual(self.request('/api/operation/install-games',{},origin='https://example.com')[0],403)
        self.assertEqual(self.request('/api/state',host='example.com')[0],403)
    def test_no_arbitrary_file_read(self):self.assertEqual(self.request('/../LICENSE')[0],404)
    def test_volumes_and_scan(self):
        code,raw=self.request('/api/volumes');v=json.loads(raw)['volumes'][0];self.assertEqual(v['role'],'games');self.assertIn('identity',v)
        code,raw=self.request('/api/games?volume='+v['id']);self.assertEqual(code,200);self.assertEqual(len(json.loads(raw)['games']),1)

    def test_bulk_art_continues_after_source_failure(self):
        volume=self.app.mounted()[0]['id']
        rows=[{'id':'one','name':'One','square':False,'can_download':True}, {'id':'two','name':'Two','square':True,'square_field':'image'}]
        with patch.object(self.app.art,'scan',return_value=rows), patch.object(self.app.art,'download',side_effect=InstallError('Source changed')), patch.object(self.app.art,'reuse') as reuse:
            self.app.submit('prepare-art',{'volume':volume})
            deadline=time.monotonic()+3
            while self.app.job['running'] and time.monotonic()<deadline:time.sleep(.01)
            self.assertFalse(self.app.job['running'])
            self.assertIsNone(self.app.job['error'])
            reuse.assert_called_once_with(str(self.card.resolve()),'two')
            self.assertEqual(len(self.app.job['result']['failures']),1)

    def test_macos_bundle_reads_real_resources_without_relaxing_card_paths(self):
        bundle=Path(self.tmp.name)/'Contents';(bundle/'Frameworks').mkdir(parents=True);(bundle/'Resources/frontend').mkdir(parents=True)
        (bundle/'Resources/frontend/compatibility.json').write_text('{}', encoding='utf-8')
        with patch('switchhome.app.sys.platform','darwin'), patch('switchhome.app.sys._MEIPASS',str(bundle/'Frameworks'),create=True):
            self.assertEqual(resource_root(),bundle/'Resources')
