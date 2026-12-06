#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb54px6-umnjib====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb54px6-umnjib exit=${code}====="
exit "$code"
