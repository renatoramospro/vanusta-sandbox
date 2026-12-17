#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr1xp6n-psfilj====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr1xp6n-psfilj exit=${code}====="
exit "$code"
