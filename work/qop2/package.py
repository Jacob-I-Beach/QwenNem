from pathlib import Path
import json, tempfile, zipfile, subprocess, sys, hashlib
here=Path(__file__).resolve().parent
root=here.parents[1]
out=root/'outputs/Qwen4-routing-observer'
pilot=out/'width-pilot'
paths={'README.md':here/'kit.md','recheck.py':here/'recheck.py','lessons.py':here/'lessons.py','LICENSE.md':out/'LICENSE.md'}
for folder,names in [
    (here,'build.py observer.rs fixtures.py run.py resume.py inspect_probe.py metrics.py report_data.py'),
    (here.parent/'qop3','build_width.py compile_width.py cases.py pilot.py scoring.py results.py structure.py check_answers.py publish_data.py dashboard.html validate_ui.py'),
    (out,'observer.patch build.json LICENSE.md report.md verification.json restart.json protocol.json per-task.csv per-layer.csv requests-mtp0.json requests-mtp1.json measurements-mtp0.json measurements-mtp1.json explorer.html'),
    (pilot,'width.patch build.json LICENSE.md report.md results.json protocol.json anchors.json answers.json paired.csv structure-diagnostic.json wrapper-audit.json development-candidates.json')]:
    for name in names.split():
        path=folder/name
        assert path.exists() and path.resolve().is_relative_to(root) and path.stat().st_size<1_000_000
        paths[path.relative_to(root).as_posix()]=path
files={k:p.read_bytes() for k,p in paths.items()}
files['SHA256.json']=(json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in files.items()},indent=2)+'\n').encode()
dest=out/'research-code.zip'
stage=here/'kit.tmp'
with zipfile.ZipFile(stage,'w') as z:
    for k,v in files.items():
        z.writestr(zipfile.ZipInfo(k,(2026,12,12,16,30,24)),v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(stage) as z:
    assert len(z.namelist())==len(files) and z.testzip() is None
    assert all((Path(tmp)/p).resolve().is_relative_to(Path(tmp).resolve()) for p in z.namelist())
    z.extractall(tmp)
    for script in ('recheck.py','lessons.py'):
        cmd=[sys.executable,'-B','-S','-X','utf8',script]
        if script=='recheck.py': cmd.insert(1,'-I')
        subprocess.run(cmd,check=True,cwd=tmp,timeout=20)
stage.replace(dest)
print(dest, len(files),'files',dest.stat().st_size,'bytes',hashlib.sha256(dest.read_bytes()).hexdigest())
