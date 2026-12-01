#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3z0pb6-edgr4b====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3z0pb6-edgr4b exit=${code}====="
exit "$code"
