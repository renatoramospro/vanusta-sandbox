#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcaafcp-y8774s====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcaafcp-y8774s exit=${code}====="
exit "$code"
