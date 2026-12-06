#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxccjduu-qf5plz====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxccjduu-qf5plz exit=${code}====="
exit "$code"
