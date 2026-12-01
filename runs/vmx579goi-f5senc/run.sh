#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx579goi-f5senc====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx579goi-f5senc exit=${code}====="
exit "$code"
