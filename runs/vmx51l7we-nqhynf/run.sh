#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx51l7we-nqhynf====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx51l7we-nqhynf exit=${code}====="
exit "$code"
