#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc6v84g-zlx1c4====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc6v84g-zlx1c4 exit=${code}====="
exit "$code"
