#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5934h1-7rxyuv====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5934h1-7rxyuv exit=${code}====="
exit "$code"
