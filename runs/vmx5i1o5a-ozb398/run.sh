#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5i1o5a-ozb398====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5i1o5a-ozb398 exit=${code}====="
exit "$code"
