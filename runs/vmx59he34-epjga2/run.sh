#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx59he34-epjga2====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx59he34-epjga2 exit=${code}====="
exit "$code"
