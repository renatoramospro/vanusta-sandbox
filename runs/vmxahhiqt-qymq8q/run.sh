#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxahhiqt-qymq8q====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'numpy' 'scikit-learn'
  python 'behavior_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxahhiqt-qymq8q exit=${code}====="
exit "$code"
