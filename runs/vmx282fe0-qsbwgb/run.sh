#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx282fe0-qsbwgb====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx282fe0-qsbwgb exit=${code}====="
exit "$code"
