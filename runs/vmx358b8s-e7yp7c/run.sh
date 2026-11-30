#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx358b8s-e7yp7c====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx358b8s-e7yp7c exit=${code}====="
exit "$code"
