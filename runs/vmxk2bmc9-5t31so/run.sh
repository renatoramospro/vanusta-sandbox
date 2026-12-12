#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxk2bmc9-5t31so====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxk2bmc9-5t31so exit=${code}====="
exit "$code"
