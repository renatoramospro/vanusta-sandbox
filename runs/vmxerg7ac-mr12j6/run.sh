#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxerg7ac-mr12j6====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'numpy'
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxerg7ac-mr12j6 exit=${code}====="
exit "$code"
