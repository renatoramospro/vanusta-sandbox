#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkbfco9-d8bfzd====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkbfco9-d8bfzd exit=${code}====="
exit "$code"
