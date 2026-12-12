#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkb3s68-4rak5r====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkb3s68-4rak5r exit=${code}====="
exit "$code"
