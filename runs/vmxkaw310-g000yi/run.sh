#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkaw310-g000yi====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkaw310-g000yi exit=${code}====="
exit "$code"
