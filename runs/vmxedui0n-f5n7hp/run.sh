#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxedui0n-f5n7hp====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'numpy' 'scikit-learn'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxedui0n-f5n7hp exit=${code}====="
exit "$code"
