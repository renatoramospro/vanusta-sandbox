#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2fxzv3-zmbacx====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2fxzv3-zmbacx exit=${code}====="
exit "$code"
