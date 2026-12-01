#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4lu30p-5u9q94====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4lu30p-5u9q94 exit=${code}====="
exit "$code"
