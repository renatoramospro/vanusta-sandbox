#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx53p69b-d02guh====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx53p69b-d02guh exit=${code}====="
exit "$code"
