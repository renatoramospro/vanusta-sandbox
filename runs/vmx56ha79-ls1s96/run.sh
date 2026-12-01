#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx56ha79-ls1s96====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx56ha79-ls1s96 exit=${code}====="
exit "$code"
