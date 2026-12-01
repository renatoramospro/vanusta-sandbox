#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx51ozbk-a6dr6d====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx51ozbk-a6dr6d exit=${code}====="
exit "$code"
