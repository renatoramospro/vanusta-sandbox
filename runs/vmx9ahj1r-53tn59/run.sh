#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9ahj1r-53tn59====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'jsonschema'
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9ahj1r-53tn59 exit=${code}====="
exit "$code"
