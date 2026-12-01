#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4y1s7i-7hd527====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4y1s7i-7hd527 exit=${code}====="
exit "$code"
