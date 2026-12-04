#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx971xv5-5j1qwg====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx971xv5-5j1qwg exit=${code}====="
exit "$code"
