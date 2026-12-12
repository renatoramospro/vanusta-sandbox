#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkpw6mx-asqyt5====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkpw6mx-asqyt5 exit=${code}====="
exit "$code"
