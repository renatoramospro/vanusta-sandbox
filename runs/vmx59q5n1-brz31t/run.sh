#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx59q5n1-brz31t====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx59q5n1-brz31t exit=${code}====="
exit "$code"
