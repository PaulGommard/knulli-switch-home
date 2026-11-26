from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
paths=list((ROOT/'frontend/payload').glob('*'))+[p for p in (ROOT/'theme/es-theme-switch2-personal').rglob('*') if p.is_file()]+[ROOT/'catalogue.json']
meta={'schema':1,'version':'0.1.0-rc1','board':'rg40xx-h','firmware_name':'KNULLI Scarab 2026/05/11 00:09','firmware_bytes':1951358976,'firmware_md5':'505255d09fddb748571783cb32a578ef','original_binary_sha256':'d02c1f349952151ba5cd5b67125e848e95279483230d1582203efd44cf37af64','upstream':'https://github.com/knulli-cfw/batocera-emulationstation','upstream_commit':'f7c5ae103815761ccd34bc55b021c6e150442c96','native_binary':'v7 tested under Linux ARM64, physical-console public-package validation pending','package_files':{p.relative_to(ROOT).as_posix():sha(p) for p in sorted(paths) if p.is_file()},'source_patch_sha256':sha(ROOT/'frontend/patches/switch-home-v7.patch')}
(ROOT/'frontend/compatibility.json').write_text(json.dumps(meta,indent=2)+'\n', encoding='utf-8')
print('Package manifest generated:',len(meta['package_files']),'files.')
