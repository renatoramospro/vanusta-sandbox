#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5a8lyd-1js8ne====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5a8lyd-1js8ne exit=${code}====="
exit "$code"
