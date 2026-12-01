#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx52z64s-91gkf4====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx52z64s-91gkf4 exit=${code}====="
exit "$code"
