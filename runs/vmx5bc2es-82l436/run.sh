#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5bc2es-82l436====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5bc2es-82l436 exit=${code}====="
exit "$code"
