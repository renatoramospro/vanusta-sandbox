#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx95rptu-x5iv6i====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx95rptu-x5iv6i exit=${code}====="
exit "$code"
