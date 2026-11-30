#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3dv0c8-obwbus====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3dv0c8-obwbus exit=${code}====="
exit "$code"
