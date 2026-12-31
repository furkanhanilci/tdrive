#!/bin/bash
# Generate only optional Cython kernels for the V2 CPU experiment.
set -eu
d=outputs/v2/compiled
mkdir -p "$d"
for package in policy/residual planning/features control/supervisor planning/canonical policy/selector;do
 name=${package#*/}
 src=src/taudrive/$package.py
 test -f "$src" || exit 1
 (
 .venv/bin/python -m cython -3 -X annotation_typing=False "$src" -o "$d/$name.c"
 gcc -O2 -fPIC -shared -I"$(.venv/bin/python -c 'import sysconfig;print(sysconfig.get_path("include"))')" "$d/$name.c" -o "$d/$name.so"
 sha256sum "$src" "$d/$name.so" > "$d/$name.sha256"
 ) &
done
wait
for name in residual features supervisor canonical selector; do sha256sum -c "$d/$name.sha256";done
PYTHONPATH=.:src .venv/bin/python scripts/v2/codegen.py
sha256sum outputs/v2/calibration.json src/taudrive/v2/control.py outputs/v2/compiled/steer.so >outputs/v2/compiled/steer.sha256
