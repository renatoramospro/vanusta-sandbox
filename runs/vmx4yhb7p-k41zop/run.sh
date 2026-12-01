#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4yhb7p-k41zop====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4yhb7p-k41zop exit=${code}====="
exit "$code"
