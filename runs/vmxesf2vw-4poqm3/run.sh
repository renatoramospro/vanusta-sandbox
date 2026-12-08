#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxesf2vw-4poqm3====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'numpy' 'tensorflow'
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxesf2vw-4poqm3 exit=${code}====="
exit "$code"
