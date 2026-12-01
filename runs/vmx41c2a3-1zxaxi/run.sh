#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx41c2a3-1zxaxi====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx41c2a3-1zxaxi exit=${code}====="
exit "$code"
