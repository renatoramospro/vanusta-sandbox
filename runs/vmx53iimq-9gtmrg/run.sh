#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx53iimq-9gtmrg====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx53iimq-9gtmrg exit=${code}====="
exit "$code"
