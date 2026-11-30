#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2u2ukc-bc8qq9====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2u2ukc-bc8qq9 exit=${code}====="
exit "$code"
