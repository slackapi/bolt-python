#!/bin/bash
# Generate API documents from the latest source code

set -e
script_dir=$(dirname "$0")
cd "${script_dir}/.."

pip install -U pip
pip install -U -r requirements/adapter_dev.txt
pip install -U -r requirements/async_dev.txt
pip install -U pdoc3
pip install .
rm -rf docs/reference

HOME="\$HOME" pdoc slack_bolt --html -o docs/reference
cp -R docs/reference/slack_bolt/* docs/reference/
rm -rf docs/reference/slack_bolt

if [ -z "${CI:-}" ]; then
  open docs/reference/index.html
fi
