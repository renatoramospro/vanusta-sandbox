#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2y7mie-b2q26h====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2y7mie-b2q26h exit=${code}====="
exit "$code"
