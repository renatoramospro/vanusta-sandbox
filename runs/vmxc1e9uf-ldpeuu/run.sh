#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc1e9uf-ldpeuu====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc1e9uf-ldpeuu exit=${code}====="
exit "$code"
