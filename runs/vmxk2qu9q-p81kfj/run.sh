#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxk2qu9q-p81kfj====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'numpy' 'scikit-learn'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxk2qu9q-p81kfj exit=${code}====="
exit "$code"
