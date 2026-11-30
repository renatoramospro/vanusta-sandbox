#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2zju6y-zcc29n====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2zju6y-zcc29n exit=${code}====="
exit "$code"
