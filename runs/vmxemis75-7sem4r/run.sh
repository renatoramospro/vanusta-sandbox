#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxemis75-7sem4r====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxemis75-7sem4r exit=${code}====="
exit "$code"
