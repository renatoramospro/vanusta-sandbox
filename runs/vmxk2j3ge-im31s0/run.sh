#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxk2j3ge-im31s0====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'numpy' 'scikit-learn'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxk2j3ge-im31s0 exit=${code}====="
exit "$code"
