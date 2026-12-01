#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx43ye1a-oicueu====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx43ye1a-oicueu exit=${code}====="
exit "$code"
