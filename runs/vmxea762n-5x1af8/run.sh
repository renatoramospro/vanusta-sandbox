#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxea762n-5x1af8====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxea762n-5x1af8 exit=${code}====="
exit "$code"
