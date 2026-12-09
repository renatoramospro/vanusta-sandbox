#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgnm100-hzw2ip====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgnm100-hzw2ip exit=${code}====="
exit "$code"
