import sys,shutil
from pathlib import Path
root=Path('outputs/figures/audit_astra/rebuilt')
root.mkdir(parents=True,exist_ok=True)
if '--profiles' in sys.argv:
 from experiments import e12_real_runtime_profiles as e
 e.OUT_TABLES=e.OUT_FIGS=root
else:
 from experiments import render_atlas_carla_and_master_pdf as e
 for p in ('g2_qwen_drive_proposer_eval.json','tables/T13_data_iteration.csv'):
  shutil.copy(Path('outputs')/p,root)
 e.TAB=e.FIG=e.OUT=root
sys.exit(e.main())
