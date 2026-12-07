#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcytxqj-b7x6av====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'numpy' 'scikit-learn' 'pandas'
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcytxqj-b7x6av exit=${code}====="
exit "$code"
