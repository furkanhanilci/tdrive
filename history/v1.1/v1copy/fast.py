"""Optional accelerated simulation bridge. Load only the source-matched local builds."""
import importlib.util as iu
import sys,hashlib
from pathlib import Path
import os
if os.environ['TAUDRIVE_CONTROL']!='v1':raise ValueError('V1 copy only')
for mod in ('policy.residual','planning.features','control.supervisor','planning.canonical','policy.selector'):
    name='taudrive.'+mod
    stem=mod.split('.')[1]
    compiled=Path('outputs/v2/compiled')
    src=Path('src')/(name.replace('.','/')+'.py')
    lib=compiled/(stem+'.so')
    lines=(compiled/(stem+'.sha256')).read_text().splitlines()
    for path,expected in zip((src,lib),lines,strict=True):
        if hashlib.sha256(path.read_bytes()).hexdigest()!=expected.split()[0]:
            raise ValueError('rebuild required '+name)
    spec=iu.spec_from_file_location(name,lib)
    obj=iu.module_from_spec(spec)
    sys.modules[name]=obj
    spec.loader.exec_module(obj)
from workers.taudrive_carla_server import main
raise SystemExit(main())
