#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxefg6ba-b6loue====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxefg6ba-b6loue exit=${code}====="
exit "$code"
