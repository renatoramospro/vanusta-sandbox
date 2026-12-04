#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9iaz3l-fgcx2s====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9iaz3l-fgcx2s exit=${code}====="
exit "$code"
