#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxec0tol-f0ip56====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxec0tol-f0ip56 exit=${code}====="
exit "$code"
