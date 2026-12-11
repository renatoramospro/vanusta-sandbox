#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjchwl8-9xutof====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjchwl8-9xutof exit=${code}====="
exit "$code"
