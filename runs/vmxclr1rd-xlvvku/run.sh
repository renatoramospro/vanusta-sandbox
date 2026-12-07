#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxclr1rd-xlvvku====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxclr1rd-xlvvku exit=${code}====="
exit "$code"
