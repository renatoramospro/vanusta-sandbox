#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb0updg-jsgpw2====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb0updg-jsgpw2 exit=${code}====="
exit "$code"
