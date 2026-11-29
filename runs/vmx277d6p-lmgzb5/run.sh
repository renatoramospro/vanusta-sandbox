#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx277d6p-lmgzb5====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx277d6p-lmgzb5 exit=${code}====="
exit "$code"
