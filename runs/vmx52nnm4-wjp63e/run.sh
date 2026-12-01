#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx52nnm4-wjp63e====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx52nnm4-wjp63e exit=${code}====="
exit "$code"
