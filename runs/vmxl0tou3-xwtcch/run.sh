#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl0tou3-xwtcch====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'PyYAML'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl0tou3-xwtcch exit=${code}====="
exit "$code"
