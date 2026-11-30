#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2vykq0-r9xss7====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2vykq0-r9xss7 exit=${code}====="
exit "$code"
