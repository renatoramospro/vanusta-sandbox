#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx39euc5-nc6003====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx39euc5-nc6003 exit=${code}====="
exit "$code"
