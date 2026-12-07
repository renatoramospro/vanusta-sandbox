#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcyica5-b495xp====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'numpy' 'scikit-learn'
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcyica5-b495xp exit=${code}====="
exit "$code"
