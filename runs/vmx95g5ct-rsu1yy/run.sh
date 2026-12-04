#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx95g5ct-rsu1yy====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx95g5ct-rsu1yy exit=${code}====="
exit "$code"
