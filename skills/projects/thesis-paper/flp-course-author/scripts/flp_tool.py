#!/usr/bin/env python3
"""FLP local author preflight. Standard library; no execution of course code.
Not a complete JSON Schema validator, malware scanner, or platform admission gate.
"""
import argparse
import hashlib
import json
import math
import mimetypes
from pathlib import Path
import re
import shutil
import stat
import sys
import time
import zipfile

SKILL = Path(__file__).resolve().parent.parent
MAX_ZIP = 100 * 1024 * 1024
MAX_TOTAL = 300 * 1024 * 1024
MAX_FILE = 100 * 1024 * 1024
MAX_COUNT = 3000
MAX_JSON = 2 * 1024 * 1024
SCHEMA = json.loads((SKILL / 'references/course.schema.json').read_text(encoding='utf-8-sig'))
RESERVED = re.compile(r'^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)', re.I)
PATH = re.compile(r'(?:[A-Za-z0-9_-](?:[A-Za-z0-9_.-]*[A-Za-z0-9_-])?/)*[A-Za-z0-9_-](?:[A-Za-z0-9_.-]*[A-Za-z0-9_-])?')
MIMES = {'.js':'text/javascript','.css':'text/css','.html':'text/html','.md':'text/markdown','.json':'application/json','.wasm':'application/wasm','.png':'image/png','.webp':'image/webp','.onnx':'application/octet-stream','.txt':'text/plain'}

class Invalid(ValueError):
    pass

def path_ok(name):
    if not isinstance(name, str) or len(name) > 512 or not PATH.fullmatch(name):
        raise Invalid(f'PATH_INVALID: {name!r}')
    if any(RESERVED.match(p) for p in name.split('/')):
        raise Invalid(f'PATH_RESERVED: {name}')
    return name

def duplicate_free(pairs):
    obj = {}
    for k,v in pairs:
        if k in obj: raise Invalid(f'JSON_DUPLICATE_KEY: {k}')
        obj[k] = v
    return obj

def parse_manifest(raw):
    if len(raw) > MAX_JSON: raise Invalid('MANIFEST_TOO_LARGE')
    def bad_constant(x): raise Invalid(f'JSON_NONFINITE: {x}')
    obj = json.loads(raw.decode('utf-8'), object_pairs_hook=duplicate_free, parse_constant=bad_constant)
    return obj

def schema_errors(value, rule, at='$'):
    """Only the assertions used by the bundled manifest schema; fail on unknown ones."""
    supported = {'$schema','$id','$defs','$ref','title','description','type','additionalProperties','required','properties','const','enum','minLength','maxLength','pattern','allOf','not','minimum','maximum','minItems','maxItems','uniqueItems','items','contains','minContains','maxContains'}
    if set(rule)-supported: return [f'{at}: unsupported schema keywords {set(rule)-supported}']
    errors=[]
    if '$ref' in rule:
        ref=rule['$ref']
        if not ref.startswith('#/'): return [f'{at}: nonlocal schema reference']
        target=SCHEMA
        for bit in ref[2:].split('/'): target=target[bit.replace('~1','/').replace('~0','~')]
        errors += schema_errors(value,target,at)
    def same(a,b):
        return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
    if 'const' in rule and not same(value,rule['const']): errors.append(f'{at}: const mismatch')
    if 'enum' in rule and not any(same(value,v) for v in rule['enum']): errors.append(f'{at}: enum mismatch')
    kind=rule.get('type')
    integer_value=type(value) is int or (type(value) is float and math.isfinite(value) and int(value)==value)
    valid_type={'object':isinstance(value,dict),'array':isinstance(value,list),'string':isinstance(value,str),'integer':integer_value}
    if kind and not valid_type.get(kind,False): return errors+[f'{at}: expected {kind}']
    for part in rule.get('allOf',[]): errors += schema_errors(value,part,at)
    if 'not' in rule and not schema_errors(value,rule['not'],at): errors.append(f'{at}: prohibited value')
    if isinstance(value,dict):
        for k in set(rule.get('required',[]))-set(value): errors.append(f'{at}.{k}: required')
        props=rule.get('properties',{})
        if rule.get('additionalProperties') is False:
            for k in set(value)-set(props): errors.append(f'{at}.{k}: unknown field')
        for k,part in props.items():
            if k in value: errors += schema_errors(value[k],part,f'{at}.{k}')
    if isinstance(value,str):
        if not rule.get('minLength',0)<=len(value)<=rule.get('maxLength',math.inf): errors.append(f'{at}: string length')
        if 'pattern' in rule and re.search(rule['pattern'],value) is None: errors.append(f'{at}: pattern mismatch')
    if type(value) in (int,float):
        if (type(value) is float and not math.isfinite(value)) or not rule.get('minimum',-math.inf)<=value<=rule.get('maximum',math.inf): errors.append(f'{at}: numeric range')
    if isinstance(value,list):
        if not rule.get('minItems',0)<=len(value)<=rule.get('maxItems',math.inf): errors.append(f'{at}: array length')
        if rule.get('uniqueItems') and len({json.dumps(v,sort_keys=True) for v in value})!=len(value): errors.append(f'{at}: duplicate items')
        if 'items' in rule:
            for i,v in enumerate(value): errors += schema_errors(v,rule['items'],f'{at}[{i}]')
        if 'contains' in rule:
            n=sum(not schema_errors(v,rule['contains'],at) for v in value)
            if not rule.get('minContains',1)<=n<=rule.get('maxContains',math.inf): errors.append(f'{at}: contains count')
    return errors

def hash_stream(stream, budget, manifest=False):
    size=0; h=hashlib.sha256(); pieces=[]
    while True:
        chunk=stream.read(65536)
        if not chunk: break
        size+=len(chunk); budget[0]+=len(chunk)
        if size>MAX_FILE or budget[0]>MAX_TOTAL: raise Invalid('QUOTA_EXCEEDED: actual decompressed bytes')
        if time.monotonic()-budget[1]>30: raise Invalid('TIMEOUT: read budget exceeded')
        if manifest:
            if size>MAX_JSON: raise Invalid('MANIFEST_TOO_LARGE')
            pieces.append(chunk)
        h.update(chunk)
    return {'bytes':size,'sha256':h.hexdigest()}, b''.join(pieces)

def inventory_files(source):
    """Read only. ZIP members are never extracted."""
    source=Path(source); seen=set(); files={}; raw=None; budget=[0,time.monotonic()]
    if source.is_symlink() or (hasattr(source,'is_junction') and source.is_junction()): raise Invalid('LINK_NOT_ALLOWED: source')
    def register(name):
        path_ok(name)
        if name.casefold() in seen: raise Invalid(f'DUPLICATE_PATH: {name}')
        seen.add(name.casefold())
        if len(seen)>MAX_COUNT: raise Invalid('QUOTA_EXCEEDED: file count')
        if name.lower().endswith(('.zip','.7z','.rar','.tar','.gz')): raise Invalid(f'NESTED_ARCHIVE: {name}')
    if source.is_dir():
        for item in sorted(source.rglob('*')):
            if item.is_symlink() or (hasattr(item,'is_junction') and item.is_junction()): raise Invalid(f'LINK_NOT_ALLOWED: {item.name}')
            if item.is_dir(): continue
            if not item.is_file(): raise Invalid(f'SPECIAL_ENTRY: {item.name}')
            name=item.relative_to(source).as_posix(); register(name)
            with item.open('rb') as f: info, content=hash_stream(f,budget,name=='course.json')
            files[name]=info
            if name=='course.json': raw=content
    else:
        if not source.is_file() or source.stat().st_size>MAX_ZIP: raise Invalid('ZIP_MISSING_OR_TOO_LARGE')
        with zipfile.ZipFile(source) as z:
            entries=z.infolist()
            if len(entries)>MAX_COUNT: raise Invalid('QUOTA_EXCEEDED: zip entries')
            directory_names=set()
            for entry in entries:
                # orig_filename retains NUL input that ZipInfo.filename may truncate.
                original=entry.orig_filename
                if original != entry.filename or '\x00' in original: raise Invalid('PATH_NUL')
                mode=entry.external_attr>>16
                kind=stat.S_IFMT(mode)
                if kind not in (0,stat.S_IFREG,stat.S_IFDIR): raise Invalid(f'SPECIAL_ENTRY: {original}')
                if entry.flag_bits&1: raise Invalid('ENCRYPTED_ZIP')
                if entry.is_dir():
                    if kind==stat.S_IFREG: raise Invalid('TYPE_MISMATCH')
                    n=path_ok(original[:-1]).casefold()
                    if n in directory_names or n in seen: raise Invalid('DUPLICATE_DIRECTORY')
                    directory_names.add(n); continue
                if kind==stat.S_IFDIR: raise Invalid('TYPE_MISMATCH')
                if original.casefold() in directory_names: raise Invalid('FILE_DIRECTORY_COLLISION')
                register(original)
                if entry.file_size>MAX_FILE: raise Invalid('QUOTA_EXCEEDED: declared bytes')
                with z.open(entry) as f: info,content=hash_stream(f,budget,original=='course.json')
                files[original]=info
                if original=='course.json': raw=content
    if raw is None: raise Invalid('MANIFEST_MISSING')
    # A file cannot also serve as an implicit directory, even with different case.
    all_names={n.casefold() for n in files}
    for name in files:
        bits=name.casefold().split('/')
        if any('/'.join(bits[:i]) in all_names for i in range(1,len(bits))): raise Invalid('FILE_DIRECTORY_COLLISION')
    return files,parse_manifest(raw)

def check(source):
    actual,m=inventory_files(source)
    errors=schema_errors(m,SCHEMA)
    if errors: raise Invalid('MANIFEST_INVALID: '+'; '.join(errors[:12]))
    if set(m['requiredCapabilities'])&set(m['optionalCapabilities']): raise Invalid('CAPABILITY_OVERLAP')
    declared={}
    for asset in m['assets']:
        name=path_ok(asset['path'])
        if name.casefold() in {p.casefold() for p in declared}: raise Invalid('DUPLICATE_ASSET')
        declared[name]=asset
    if set(declared)!=set(actual)-{'course.json'}: raise Invalid('ASSET_SET_MISMATCH')
    refs=[m['entry'],m['cover'],m['license']['file'],*m['resources'].values()]
    for s in m['assetSources']: refs+=s['files']
    if any(r not in declared for r in refs): raise Invalid('ASSET_REFERENCE_MISSING')
    for name,a in declared.items():
        if actual[name]['bytes']!=a['bytes'] or actual[name]['sha256']!=a['sha256']: raise Invalid(f'ASSET_HASH_OR_SIZE_MISMATCH: {name}')
    return {'status':'preflight-passed','courseId':m['id'],'version':m['version'],'fileCount':len(actual),'bytes':sum(v['bytes'] for v in actual.values()),'checks':['path-and-entry-limits','manifest-assertion-subset','reference-set','actual-size-and-sha256'],'notVerified':['full-JSON-Schema-conformance','script-safety','runtime-handshake','save-reopen','fullscreen','AI-truthfulness','teaching-review'],'publishApproved':False}

def inventory(source):
    source=Path(source).resolve()
    if not source.is_dir(): raise Invalid('INVENTORY_REQUIRES_DIRECTORY')
    actual,m=inventory_files(source)
    m['assets']=[{'path':name,**info,'mediaType':MIMES.get(Path(name).suffix.lower(),mimetypes.guess_type(name)[0] or 'application/octet-stream')} for name,info in actual.items() if name!='course.json']
    (source/'course.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return {'status':'inventory-written','assets':len(m['assets'])}

def pack(source,output,allow_template=False):
    source=Path(source).resolve(); output=Path(output).resolve()
    result=check(source)
    if not source.is_dir(): raise Invalid('PACK_REQUIRES_DIRECTORY')
    if result['courseId'].startswith('flp-protocol-practice') and not allow_template: raise Invalid('TEMPLATE_ONLY: use --allow-template for protocol practice; never publish it as a lesson')
    if output.exists() or output.is_relative_to(source): raise Invalid('OUTPUT_EXISTS_OR_INSIDE_INPUT')
    output.parent.mkdir(parents=True,exist_ok=True)
    # Exclusive creation prevents accidental overwrite. No uploaded script executes.
    with output.open('xb') as out:
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
            for p in sorted(source.rglob('*')):
                if p.is_file(): z.write(p,p.relative_to(source).as_posix())
    check(output)
    result.update(output=str(output),packageSha256=hashlib.sha256(output.read_bytes()).hexdigest())
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    for cmd in ('check','inventory'): sub.add_parser(cmd).add_argument('source')
    p=sub.add_parser('pack'); p.add_argument('source'); p.add_argument('output'); p.add_argument('--allow-template',action='store_true')
    p=sub.add_parser('init'); p.add_argument('output')
    a=parser.parse_args()
    try:
        if a.command=='check': result=check(a.source)
        elif a.command=='inventory': result=inventory(a.source)
        elif a.command=='pack': result=pack(a.source,a.output,a.allow_template)
        else:
            dst=Path(a.output)
            if dst.exists(): raise Invalid('OUTPUT_EXISTS')
            shutil.copytree(SKILL/'assets/course-template',dst)
            result={'status':'template-copied','output':str(dst.resolve()),'publishApproved':False}
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (Invalid,OSError,ValueError,zipfile.BadZipFile,RuntimeError) as error:
        print(json.dumps({'status':'failed','error':str(error),'publishApproved':False},ensure_ascii=False),file=sys.stderr)
        return 1
    return 0

if __name__=='__main__': sys.exit(main())
