#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx58qfk1-h5aqv5====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx58qfk1-h5aqv5 exit=${code}====="
exit "$code"
