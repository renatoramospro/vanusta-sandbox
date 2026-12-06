#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcai63s-4vesfu====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcai63s-4vesfu exit=${code}====="
exit "$code"
