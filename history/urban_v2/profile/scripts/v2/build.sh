set -eu
.venv/bin/python -m cython --cplus src/taudrive/v2/rollout.pyx -o outputs/v2/rollout.cpp
g++ -O3 -fPIC -shared -I"$(.venv/bin/python -c 'import sysconfig;print(sysconfig.get_path("include"))')" outputs/v2/rollout.cpp -o outputs/v2/rollout.so
mv outputs/v2/rollout.so src/taudrive/v2/rollout.so
