#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2xpyuz-nt50jb====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2xpyuz-nt50jb exit=${code}====="
exit "$code"
