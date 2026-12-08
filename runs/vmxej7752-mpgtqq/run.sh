#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxej7752-mpgtqq====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxej7752-mpgtqq exit=${code}====="
exit "$code"
