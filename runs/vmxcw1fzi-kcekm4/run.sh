#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcw1fzi-kcekm4====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcw1fzi-kcekm4 exit=${code}====="
exit "$code"
