#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcb83q2-7owc2t====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'PyJWT'
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcb83q2-7owc2t exit=${code}====="
exit "$code"
