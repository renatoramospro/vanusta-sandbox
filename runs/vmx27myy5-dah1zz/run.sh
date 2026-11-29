#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx27myy5-dah1zz====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx27myy5-dah1zz exit=${code}====="
exit "$code"
