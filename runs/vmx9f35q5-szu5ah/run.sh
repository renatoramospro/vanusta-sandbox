#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9f35q5-szu5ah====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9f35q5-szu5ah exit=${code}====="
exit "$code"
