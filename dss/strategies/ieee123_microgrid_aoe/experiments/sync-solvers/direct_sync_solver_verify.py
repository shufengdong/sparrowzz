import argparse,json,pathlib,subprocess,os,sys,tomllib
p=argparse.ArgumentParser();p.add_argument('crate');p.add_argument('--override',action='append',default=[]);p.add_argument('--lib-test');p.add_argument('--integration');p.add_argument('--filter',default='');p.add_argument('--baseline');p.add_argument('--without-backends',action='store_true');p.add_argument('--out-dir',default='/tmp');a=p.parse_args()
root=pathlib.Path.cwd();cache=root/'target/psa-full-regression-cache-20261204/release';deps=cache/'deps';fp=cache/'.fingerprint';name=a.crate.replace('-','_');overrides=dict(x.split('=',1) for x in a.override)
def readcfg(path):
 try:return json.loads(path.read_text())
 except:return None
candidates=[]
for f in fp.glob(f'{a.crate}-*/lib-{name}.json'):
 d=readcfg(f)
 if d and d['rustc']==5244445300240561903 and (not a.baseline or f.parent.name.endswith(a.baseline)):candidates.append((f,d))
if not candidates:raise RuntimeError('no compatible baseline')
f,cfg=max(candidates,key=lambda item:item[0].stat().st_mtime)
def finddep(dep,value):
 for f in fp.glob(f'*/lib-{dep}'):
  if f.stat().st_size!=16:continue
  try:v=int.from_bytes(bytes.fromhex(f.read_text()),'little')
  except:continue
  if v==value:
   h=f.parent.name.rsplit('-',1)[1]
   for ext in ['rlib','so']:
    candidate=deps/f'lib{dep}-{h}.{ext}'
    if candidate.exists():return candidate
 candidates=[]
 for f in fp.glob(f'*/lib-{dep}.json'):
  d=readcfg(f)
  if not d or d.get('rustc')!=5244445300240561903:continue
  h=f.parent.name.rsplit('-',1)[1]
  for ext in ['rlib','so']:
   candidate=deps/f'lib{dep}-{h}.{ext}'
   if candidate.exists():candidates.append(candidate)
 if candidates:
  candidate=max(candidates,key=lambda x:x.stat().st_mtime);print('dependency refreshed',dep,candidate.name,flush=True);return candidate
 raise RuntimeError(f'missing dependency fingerprint: {dep} {value}')
features=json.loads(cfg['features']);externs={}
if a.without_backends:features=[f for f in features if f not in ['solvers','nlp','ipopt','highs','milp_highs-static','milp_highs-dynamic','mumps-static','mumps-dynamic','intel-mkl-static','intel-mkl-dynamic','milp_cbc-static','milp_cbc-dynamic']]
outdir=pathlib.Path(a.out_dir);outdir.mkdir(parents=True,exist_ok=True)
manifest=outdir/f'{name}_direct_manifest.json'
if a.integration and manifest.exists():
 saved=json.loads(manifest.read_text());features=saved['features'];externs={k:pathlib.Path(v) for k,v in saved['externs'].items()}
else:
 for _,dep,_,value in cfg['deps']:
  if dep=='build_script_build':continue
  externs[dep]=pathlib.Path(overrides.get(dep) or finddep(dep,value))
externs.update({k:pathlib.Path(v) for k,v in overrides.items()})
if a.lib_test:
 dev=tomllib.loads((root/a.crate/'Cargo.toml').read_text()).get('dev-dependencies',{})
 for dependency in dev:
  key=dependency.replace('-','_')
  if key not in externs:
   try:externs[key]=finddep(key,-1)
   except RuntimeError:pass
if a.integration:
 source=root/a.crate/'tests'/f'{a.integration}.rs';output=outdir/f'{name}_{a.integration}_direct_tests';externs[name]=outdir/f'lib{name}_sync_direct.rlib';test=True
else:
 source=root/a.crate/'src/lib.rs';test=bool(a.lib_test);output=outdir/(f'{name}_lib_direct_tests' if test else f'lib{name}_sync_direct.rlib')
cmd=['rustc','+1.99.0','--edition=2024',str(source),'-C','opt-level=1','-C','linker-features=-lld','-L',f'dependency={deps}','-L',f'dependency={outdir}','-o',str(output)]
cmd+=['--test'] if test else ['--crate-name',name,'--crate-type','rlib','-C','metadata=sync_direct_'+name]
for feature in features:cmd+=['--cfg',f'feature="{feature}"']
for dep,file in externs.items():cmd+=['--extern',f'{dep}={file}']
old=json.load(open('/tmp/codex-aoe-rustc-command.json'))
for n,x in enumerate(old[:-1]):
 if x=='-L' and old[n+1].startswith('native='):cmd+=['-L',old[n+1]]
for d in (cache/'build').glob('*/out'):
 for sub in ['', 'lib','Cnlp','Ipopt-3.14.20','Mumps-5.9.1','OpenBLAS-0.3.32']:
  native=d/sub
  if native.exists():cmd+=['-L',f'native={native}']
env=os.environ.copy();env['CARGO_MANIFEST_DIR']=str(root/a.crate);env['CARGO_PKG_VERSION']='0.1.0'
if a.crate=='eig-domain':
 outs=[x for x in (cache/'build').glob('eig-domain-*/out') if (x/'protos/mod.rs').exists()]
 if outs:env['OUT_DIR']=str(max(outs,key=lambda x:x.stat().st_mtime))
print('baseline',f.parent.name,'output',output,flush=True)
result=subprocess.run(cmd,env=env)
if result.returncode:sys.exit(result.returncode)
if not test:manifest.write_text(json.dumps({'features':features,'externs':{k:str(v) for k,v in externs.items()}},indent=2))
if test:
 filter_=a.filter or a.lib_test or ''
 sys.exit(subprocess.run([str(output),filter_,'--nocapture']).returncode)
