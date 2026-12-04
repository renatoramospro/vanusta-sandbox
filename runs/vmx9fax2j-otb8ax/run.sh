#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9fax2j-otb8ax====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9fax2j-otb8ax exit=${code}====="
exit "$code"
