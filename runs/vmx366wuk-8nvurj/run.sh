#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx366wuk-8nvurj====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx366wuk-8nvurj exit=${code}====="
exit "$code"
