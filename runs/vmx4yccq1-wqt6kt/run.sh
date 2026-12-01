#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4yccq1-wqt6kt====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4yccq1-wqt6kt exit=${code}====="
exit "$code"
