#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeaerff-vm0n5a====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeaerff-vm0n5a exit=${code}====="
exit "$code"
