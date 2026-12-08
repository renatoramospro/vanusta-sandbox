#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxewpbar-rpcfrl====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxewpbar-rpcfrl exit=${code}====="
exit "$code"
