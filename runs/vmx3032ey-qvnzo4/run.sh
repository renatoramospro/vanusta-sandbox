#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3032ey-qvnzo4====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'numpy'
  python 'poc_fl.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3032ey-qvnzo4 exit=${code}====="
exit "$code"
