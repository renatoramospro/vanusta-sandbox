#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2s5kdj-qgq05p====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2s5kdj-qgq05p exit=${code}====="
exit "$code"
