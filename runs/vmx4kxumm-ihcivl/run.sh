#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4kxumm-ihcivl====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4kxumm-ihcivl exit=${code}====="
exit "$code"
