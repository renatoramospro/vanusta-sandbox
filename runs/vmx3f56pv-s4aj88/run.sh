#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3f56pv-s4aj88====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3f56pv-s4aj88 exit=${code}====="
exit "$code"
