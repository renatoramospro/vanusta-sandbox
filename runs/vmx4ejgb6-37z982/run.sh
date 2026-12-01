#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4ejgb6-37z982====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4ejgb6-37z982 exit=${code}====="
exit "$code"
