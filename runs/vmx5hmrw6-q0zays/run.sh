#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5hmrw6-q0zays====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5hmrw6-q0zays exit=${code}====="
exit "$code"
