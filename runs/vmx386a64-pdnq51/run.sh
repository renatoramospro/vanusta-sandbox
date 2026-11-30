#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx386a64-pdnq51====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx386a64-pdnq51 exit=${code}====="
exit "$code"
