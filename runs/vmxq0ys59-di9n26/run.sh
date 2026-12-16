#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq0ys59-di9n26====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq0ys59-di9n26 exit=${code}====="
exit "$code"
