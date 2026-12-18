"""Behavioral tests for local author tooling; no browser/platform claims."""
import copy
import json
from pathlib import Path
import shutil
import stat
import tempfile
import zipfile
import flp_tool as f

results=[]
def record(name,fn,fail=False):
    try:
        fn()
        if fail: raise AssertionError('Invalid input was accepted')
    except f.Invalid:
        if not fail: raise
    results.append({'check':name,'result':'passed'})

with tempfile.TemporaryDirectory(prefix='flp-selftest-',dir=f.SKILL.parent) as temp:
    root=Path(temp).resolve()
    # Restrict all fixtures and TemporaryDirectory cleanup to the teacher-tools directory.
    assert root.is_relative_to(f.SKILL.parent.resolve()) and root!=f.SKILL.parent.resolve()
    original=f.SKILL/'assets/course-template'; c=root/'course';shutil.copytree(original,c)
    record('valid directory with actual assets',lambda:f.check(c))
    record('template cannot be packed as a formal lesson by default',lambda:f.pack(c,root/'deny.zip'),True)
    record('practice ZIP roundtrip actual hashes',lambda:f.pack(c,root/'practice.zip',True))
    record('ZIP read-only checking',lambda:f.check(root/'practice.zip'))
    marker=root/'existing.zip';marker.write_bytes(b'preserve-me')
    record('existing output never overwritten',lambda:f.pack(c,marker,True),True)
    assert marker.read_bytes()==b'preserve-me'
    app=c/'web/app.js';good=app.read_bytes();app.write_bytes(good+b'\n//tampered')
    record('resource tampering rejected',lambda:f.check(c),True);app.write_bytes(good)
    manifest=c/'course.json';good_manifest=manifest.read_bytes();data=json.loads(good_manifest)
    for name,change in [('missing manifest identity',lambda m:m.pop('id')),('unsupported protocol',lambda m:m.update(protocol='fake')),('unknown manifest field',lambda m:m.update(publishApproved=True))]:
        mutated=copy.deepcopy(data);change(mutated);manifest.write_text(json.dumps(mutated),encoding='utf-8');record(name,lambda:f.check(c),True)
    manifest.write_bytes(b'{"id":"x","id":"y"}')
    record('duplicate JSON keys rejected',lambda:f.check(c),True);manifest.write_bytes(good_manifest)
    rogue=c/'unlisted.js';rogue.write_text('/* not declared */',encoding='utf-8')
    record('unlisted resource rejected',lambda:f.check(c),True);rogue.unlink()
    def archive(name,entries):
        path=root/name
        with zipfile.ZipFile(path,'w') as z:
            for key,value in entries:z.writestr(key,value)
        return path
    for name,entry in [('zip traversal','../outside.txt'),('windows reserved path','assets/CON.txt'),('absolute zip path','/outside.txt'),('UNC zip path','//server/share/a.txt'),('nested archive','assets/nested.zip')]:
        p=archive(name.replace(' ','-')+'.zip',[(entry,b'x')]);record(name,lambda p=p:f.check(p),True)
    p=archive('case-collision.zip',[('web/A.js',b'a'),('web/a.js',b'b')]);record('case-normalized collision',lambda:f.check(p),True)
    link=zipfile.ZipInfo('shortcut');link.create_system=3;link.external_attr=(stat.S_IFLNK|0o777)<<16
    p=archive('symlink.zip',[(link,b'../../outside')]);record('symlink entry rejected',lambda:f.check(p),True)
    p=archive('file-dir.zip',[('web',b'x'),('web/app.js',b'y')]);record('file and directory collision',lambda:f.check(p),True)
    old=f.MAX_TOTAL;f.MAX_TOTAL=1024
    try:record('actual expanded bytes limited',lambda:f.check(root/'practice.zip'),True)
    finally:f.MAX_TOTAL=old
    assert not (root.parent/'outside.txt').exists()
print(json.dumps({'results':results,'passed':len(results),'scope':'local tool behavior only; runtime/browser/teaching not tested'},ensure_ascii=False,indent=2))
