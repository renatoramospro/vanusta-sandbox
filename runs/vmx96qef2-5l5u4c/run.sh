#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx96qef2-5l5u4c====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx96qef2-5l5u4c exit=${code}====="
exit "$code"
