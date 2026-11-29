#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2a3toj-kb1reg====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2a3toj-kb1reg exit=${code}====="
exit "$code"
