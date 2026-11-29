#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2aosvl-o1c1fg====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2aosvl-o1c1fg exit=${code}====="
exit "$code"
