#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb4t37r-vncnea====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb4t37r-vncnea exit=${code}====="
exit "$code"
