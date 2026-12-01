#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5c3ab8-3kjk9o====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5c3ab8-3kjk9o exit=${code}====="
exit "$code"
