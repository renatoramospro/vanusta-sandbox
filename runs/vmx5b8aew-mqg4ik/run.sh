#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5b8aew-mqg4ik====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5b8aew-mqg4ik exit=${code}====="
exit "$code"
