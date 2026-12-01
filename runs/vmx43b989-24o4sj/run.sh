#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx43b989-24o4sj====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx43b989-24o4sj exit=${code}====="
exit "$code"
