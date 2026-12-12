#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkbr5zs-1tkx7o====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkbr5zs-1tkx7o exit=${code}====="
exit "$code"
