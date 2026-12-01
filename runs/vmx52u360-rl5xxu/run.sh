#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx52u360-rl5xxu====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx52u360-rl5xxu exit=${code}====="
exit "$code"
