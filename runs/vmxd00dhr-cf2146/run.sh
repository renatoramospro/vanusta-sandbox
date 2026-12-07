#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd00dhr-cf2146====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'numpy' 'pandas' 'scipy' 'scikit-learn'
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd00dhr-cf2146 exit=${code}====="
exit "$code"
