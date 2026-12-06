#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb405eg-m1i59r====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb405eg-m1i59r exit=${code}====="
exit "$code"
