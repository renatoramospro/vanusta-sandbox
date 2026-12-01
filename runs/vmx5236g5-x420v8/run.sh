#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5236g5-x420v8====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5236g5-x420v8 exit=${code}====="
exit "$code"
