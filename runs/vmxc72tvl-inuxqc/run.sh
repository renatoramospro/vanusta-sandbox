#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc72tvl-inuxqc====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc72tvl-inuxqc exit=${code}====="
exit "$code"
