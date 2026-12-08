#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeqdz20-9f7rzi====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeqdz20-9f7rzi exit=${code}====="
exit "$code"
