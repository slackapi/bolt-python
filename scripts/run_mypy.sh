#!/bin/bash
# ./scripts/run_mypy.sh

script_dir=$(dirname $0)
cd ${script_dir}/..

if [[ "$1" != "--no-install" ]]; then
  ./scripts/install.sh requirements/async_dev.txt requirements/adapter_dev.txt requirements/dev_tools.txt
fi

mypy --config-file pyproject.toml
