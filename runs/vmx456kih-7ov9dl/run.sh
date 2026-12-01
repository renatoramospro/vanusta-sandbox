#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx456kih-7ov9dl====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx456kih-7ov9dl exit=${code}====="
exit "$code"
