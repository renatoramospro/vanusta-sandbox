#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx0qda1h-ik0nfb====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx0qda1h-ik0nfb exit=${code}====="
exit "$code"
