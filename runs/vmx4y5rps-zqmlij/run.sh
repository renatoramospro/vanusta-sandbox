#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4y5rps-zqmlij====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4y5rps-zqmlij exit=${code}====="
exit "$code"
