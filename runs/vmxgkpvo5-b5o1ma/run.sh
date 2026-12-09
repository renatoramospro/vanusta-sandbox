#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgkpvo5-b5o1ma====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgkpvo5-b5o1ma exit=${code}====="
exit "$code"
