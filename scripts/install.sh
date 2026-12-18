#!/bin/bash
# ./scripts/install.sh
# Installs the project and its dependencies
# all: ./scripts/install.sh
# specific files: ./scripts/install.sh requirements/test.txt

set -e

script_dir=$(dirname $0)
cd ${script_dir}/..
rm -rf ./slack_bolt.egg-info

if [ $# -eq 0 ]; then
    set -- requirements/test_async.txt requirements/adapter_dev.txt requirements/test_adapter.txt requirements/dev_tools.txt
fi
requirements=(-e .)
for file in "$@"; do
    requirements+=(-r "$file")
done

# The package causes a conflict with moto
python -m pip uninstall -y python-lambda

if python -c 'import sys; sys.exit(sys.version_info < (3, 8))'; then
    python -m pip install -r requirements/uv.txt
    python -m uv pip install -U "${requirements[@]}"
else
    python -m pip install -U pip
    python -m pip install -U "${requirements[@]}"
fi
