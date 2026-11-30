#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3be5cl-q5af68====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3be5cl-q5af68 exit=${code}====="
exit "$code"
