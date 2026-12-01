#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3xwi31-n2dum8====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'PyYAML'
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3xwi31-n2dum8 exit=${code}====="
exit "$code"
