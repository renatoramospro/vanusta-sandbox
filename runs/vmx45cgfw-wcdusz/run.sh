#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx45cgfw-wcdusz====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx45cgfw-wcdusz exit=${code}====="
exit "$code"
