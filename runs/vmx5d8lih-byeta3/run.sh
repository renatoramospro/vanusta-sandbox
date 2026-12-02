#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5d8lih-byeta3====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5d8lih-byeta3 exit=${code}====="
exit "$code"
