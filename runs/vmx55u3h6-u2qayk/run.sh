#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx55u3h6-u2qayk====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx55u3h6-u2qayk exit=${code}====="
exit "$code"
