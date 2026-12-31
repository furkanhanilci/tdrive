import shutil
from pathlib import Path
from experiments import render_atlas_core as e
root=Path('outputs/figures/audit_astra/core')
root.mkdir(exist_ok=True)
for p in ['G02_coverage.csv','G19_e7_residual.csv','G20_age.csv','G22_faults.csv']:
 shutil.copy(e.FIG/p,root)
shutil.copy(e.TAB/'T09_xai.csv',root)
e.TAB=e.FIG=root
e.main()
