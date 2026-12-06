#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc4to0x-zla8ip====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc4to0x-zla8ip exit=${code}====="
exit "$code"
