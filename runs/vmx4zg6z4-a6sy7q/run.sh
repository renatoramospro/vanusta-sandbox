#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4zg6z4-a6sy7q====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4zg6z4-a6sy7q exit=${code}====="
exit "$code"
