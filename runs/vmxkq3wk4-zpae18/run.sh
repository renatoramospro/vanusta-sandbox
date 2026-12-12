#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkq3wk4-zpae18====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkq3wk4-zpae18 exit=${code}====="
exit "$code"
