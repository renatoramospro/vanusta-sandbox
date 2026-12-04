#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx8znbrf-bfe0su====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx8znbrf-bfe0su exit=${code}====="
exit "$code"
