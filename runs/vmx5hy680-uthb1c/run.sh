#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5hy680-uthb1c====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5hy680-uthb1c exit=${code}====="
exit "$code"
