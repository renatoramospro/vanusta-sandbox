#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx54zafd-3xdcf7====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx54zafd-3xdcf7 exit=${code}====="
exit "$code"
