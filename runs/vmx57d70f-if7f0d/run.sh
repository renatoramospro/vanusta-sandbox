#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx57d70f-if7f0d====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx57d70f-if7f0d exit=${code}====="
exit "$code"
