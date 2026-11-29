#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx28jkig-67o3i5====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx28jkig-67o3i5 exit=${code}====="
exit "$code"
