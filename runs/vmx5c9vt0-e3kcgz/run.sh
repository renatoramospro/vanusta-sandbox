#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5c9vt0-e3kcgz====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5c9vt0-e3kcgz exit=${code}====="
exit "$code"
