#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxuwi51h-n6jm51====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxuwi51h-n6jm51 exit=${code}====="
exit "$code"
