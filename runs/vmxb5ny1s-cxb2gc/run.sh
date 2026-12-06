#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb5ny1s-cxb2gc====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb5ny1s-cxb2gc exit=${code}====="
exit "$code"
