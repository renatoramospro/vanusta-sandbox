#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2jwche-9g6ido====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2jwche-9g6ido exit=${code}====="
exit "$code"
