#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2zx83g-cofp42====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'numpy'
  python 'poc_fl.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2zx83g-cofp42 exit=${code}====="
exit "$code"
