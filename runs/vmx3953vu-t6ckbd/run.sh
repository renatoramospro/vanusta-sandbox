#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3953vu-t6ckbd====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3953vu-t6ckbd exit=${code}====="
exit "$code"
