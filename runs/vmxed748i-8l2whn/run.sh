#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxed748i-8l2whn====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'numpy' 'scikit-learn'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxed748i-8l2whn exit=${code}====="
exit "$code"
