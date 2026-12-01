#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4z717b-19lzro====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4z717b-19lzro exit=${code}====="
exit "$code"
