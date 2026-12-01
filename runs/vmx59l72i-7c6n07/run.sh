#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx59l72i-7c6n07====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx59l72i-7c6n07 exit=${code}====="
exit "$code"
