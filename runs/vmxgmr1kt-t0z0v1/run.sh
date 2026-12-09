#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgmr1kt-t0z0v1====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgmr1kt-t0z0v1 exit=${code}====="
exit "$code"
