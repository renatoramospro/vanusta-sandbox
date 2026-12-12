#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxk32m1c-el87f6====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'numpy' 'scikit-learn'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxk32m1c-el87f6 exit=${code}====="
exit "$code"
