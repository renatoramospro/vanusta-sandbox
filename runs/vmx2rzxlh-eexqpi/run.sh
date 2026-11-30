#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2rzxlh-eexqpi====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2rzxlh-eexqpi exit=${code}====="
exit "$code"
