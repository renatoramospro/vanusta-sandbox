#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj87cct-cgwfhr====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj87cct-cgwfhr exit=${code}====="
exit "$code"
