#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2zeiqe-i6z42r====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2zeiqe-i6z42r exit=${code}====="
exit "$code"
