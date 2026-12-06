#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc7m5wj-wnvsll====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc7m5wj-wnvsll exit=${code}====="
exit "$code"
