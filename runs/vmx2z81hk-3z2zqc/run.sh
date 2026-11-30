#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2z81hk-3z2zqc====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2z81hk-3z2zqc exit=${code}====="
exit "$code"
