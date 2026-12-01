#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx57k0cy-oaws96====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx57k0cy-oaws96 exit=${code}====="
exit "$code"
