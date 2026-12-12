#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkqysn5-qexo3f====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkqysn5-qexo3f exit=${code}====="
exit "$code"
