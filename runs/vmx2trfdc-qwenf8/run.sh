#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2trfdc-qwenf8====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'numpy' 'pandas' 'scikit-learn'
  python 'capacity_planner.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2trfdc-qwenf8 exit=${code}====="
exit "$code"
