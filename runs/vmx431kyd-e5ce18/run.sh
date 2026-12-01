#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx431kyd-e5ce18====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx431kyd-e5ce18 exit=${code}====="
exit "$code"
