#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx382kp6-mswbup====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx382kp6-mswbup exit=${code}====="
exit "$code"
