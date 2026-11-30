#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2xm2xs-m3eha1====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2xm2xs-m3eha1 exit=${code}====="
exit "$code"
