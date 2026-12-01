#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4efobu-o0d4rk====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4efobu-o0d4rk exit=${code}====="
exit "$code"
