#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx54vgly-2cuy3n====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx54vgly-2cuy3n exit=${code}====="
exit "$code"
