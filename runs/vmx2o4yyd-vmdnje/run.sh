#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2o4yyd-vmdnje====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2o4yyd-vmdnje exit=${code}====="
exit "$code"
