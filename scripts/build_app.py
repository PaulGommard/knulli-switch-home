"""Build on the target desktop OS. Does not publish, sign with an account, or access SD cards."""
from pathlib import Path
import importlib.metadata,json,platform,shutil,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[1]
def main():
    subprocess.run([sys.executable,str(ROOT/'scripts/check_public.py')],check=True,cwd=ROOT)
    # Include the installed dependency licence texts in the packaged distribution.
    out=ROOT/'build/dependency-licenses';out.mkdir(parents=True,exist_ok=True)
    for name in ['Pillow','certifi','PySquashfsImage']:
        dist=importlib.metadata.distribution(name)
        for f in dist.files or []:
            if any(x in str(f).lower() for x in ['license','copying']) and dist.locate_file(f).is_file():
                shutil.copyfile(dist.locate_file(f),out/(name+'-'+Path(str(f)).name))
    args=[sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onedir','--windowed','--name','KNULLI Switch Home','--collect-all','PySquashfsImage','--collect-all','certifi']
    for folder in ['ui','theme','frontend','licenses','docs']:
        args+=['--add-data',str(ROOT/folder)+':'+folder]
    args+=['--add-data',str(ROOT/'catalogue.json')+':.','--add-data',str(out)+':dependency-licenses']
    for name in ['LICENSE','THIRD_PARTY.md','README.md']:
        args+=['--add-data',str(ROOT/name)+':.']
    if platform.system()=='Darwin':args+=['--osx-bundle-identifier','io.github.paulgommard.knulli-switch-home']
    args+=[str(ROOT/'launch.py')]
    subprocess.run(args,cwd=ROOT,check=True)
    target=ROOT/'dist'/('KNULLI Switch Home.app' if platform.system()=='Darwin' else 'KNULLI Switch Home')
    filename='KNULLI-Switch-Home-0.1.0-rc1-'+platform.system().lower()+'-'+platform.machine()+'.zip'
    if platform.system()=='Darwin':subprocess.run(['ditto','-c','-k','--sequesterRsrc','--keepParent',str(target),str(ROOT/'dist'/filename)],check=True)
    else:
        with zipfile.ZipFile(ROOT/'dist'/filename,'w',zipfile.ZIP_DEFLATED) as archive:
            for f in target.rglob('*'):
                if f.is_file():archive.write(f,f.relative_to(target.parent))
    print(ROOT/'dist'/filename)
if __name__=='__main__':main()
