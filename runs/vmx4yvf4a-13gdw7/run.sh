#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4yvf4a-13gdw7====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4yvf4a-13gdw7 exit=${code}====="
exit "$code"
