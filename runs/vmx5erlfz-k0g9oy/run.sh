#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5erlfz-k0g9oy====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5erlfz-k0g9oy exit=${code}====="
exit "$code"
