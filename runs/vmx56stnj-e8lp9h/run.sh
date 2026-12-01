#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx56stnj-e8lp9h====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx56stnj-e8lp9h exit=${code}====="
exit "$code"
