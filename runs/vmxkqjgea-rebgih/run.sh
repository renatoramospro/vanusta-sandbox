#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkqjgea-rebgih====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkqjgea-rebgih exit=${code}====="
exit "$code"
