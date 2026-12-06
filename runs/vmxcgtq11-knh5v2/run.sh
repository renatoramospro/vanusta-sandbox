#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcgtq11-knh5v2====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcgtq11-knh5v2 exit=${code}====="
exit "$code"
