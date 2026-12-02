#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5i6po8-9i1z6y====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5i6po8-9i1z6y exit=${code}====="
exit "$code"
