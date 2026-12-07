#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxckw7rk-q21l68====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxckw7rk-q21l68 exit=${code}====="
exit "$code"
