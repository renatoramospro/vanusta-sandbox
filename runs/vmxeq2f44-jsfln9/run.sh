#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeq2f44-jsfln9====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeq2f44-jsfln9 exit=${code}====="
exit "$code"
