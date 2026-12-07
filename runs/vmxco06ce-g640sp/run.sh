#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxco06ce-g640sp====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxco06ce-g640sp exit=${code}====="
exit "$code"
