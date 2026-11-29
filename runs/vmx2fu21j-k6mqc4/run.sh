#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2fu21j-k6mqc4====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2fu21j-k6mqc4 exit=${code}====="
exit "$code"
