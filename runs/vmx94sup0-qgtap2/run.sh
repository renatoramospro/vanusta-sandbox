#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx94sup0-qgtap2====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx94sup0-qgtap2 exit=${code}====="
exit "$code"
