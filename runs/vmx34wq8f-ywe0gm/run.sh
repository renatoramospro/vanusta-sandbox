#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx34wq8f-ywe0gm====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx34wq8f-ywe0gm exit=${code}====="
exit "$code"
