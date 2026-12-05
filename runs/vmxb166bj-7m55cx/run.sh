#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb166bj-7m55cx====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb166bj-7m55cx exit=${code}====="
exit "$code"
