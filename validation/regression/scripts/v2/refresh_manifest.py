"""Refresh only the explicitly revised sources. Refuse unexpected changes."""
import hashlib
from pathlib import Path
for name in ('profile','calibrated'):
    path=Path('outputs/v2/'+name+'.sha256')
    lines=[]
    for line in path.read_text().splitlines():
        digest,f=line.split()
        actual=hashlib.sha256(Path(f).read_bytes()).hexdigest()
        if actual!=digest and f not in ('src/taudrive/v2/preview.py','workers/taudrive_carla_server.py','experiments/carla_extended_campaign.py','scripts/v2/campaign.py'):
            raise ValueError(f)
        lines.append(actual+'  '+f+'\n')
    path.write_text(''.join(lines))
