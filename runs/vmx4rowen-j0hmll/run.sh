#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4rowen-j0hmll====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4rowen-j0hmll exit=${code}====="
exit "$code"
