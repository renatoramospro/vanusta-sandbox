#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkzv4vt-ybm1bz====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkzv4vt-ybm1bz exit=${code}====="
exit "$code"
