set -eu
tool=${RUFF:-/tmp/astra-lint/bin/ruff}
"$tool" --version
"$tool" check --no-cache --isolated --target-version py310 --select F,B,E9 --output-format concise $(awk -F, '/^(src|experiments|tests|workers)\/.*\.py,/{print $1}' scripts/audit_astra/inventory.csv)
