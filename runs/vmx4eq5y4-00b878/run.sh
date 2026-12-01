#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4eq5y4-00b878====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4eq5y4-00b878 exit=${code}====="
exit "$code"
