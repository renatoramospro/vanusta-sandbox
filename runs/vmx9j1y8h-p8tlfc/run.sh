#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9j1y8h-p8tlfc====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'psutil'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9j1y8h-p8tlfc exit=${code}====="
exit "$code"
