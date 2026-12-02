#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5dsxz6-91nkpk====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5dsxz6-91nkpk exit=${code}====="
exit "$code"
