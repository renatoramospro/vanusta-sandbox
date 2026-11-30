#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx32vak9-oxut6c====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx32vak9-oxut6c exit=${code}====="
exit "$code"
