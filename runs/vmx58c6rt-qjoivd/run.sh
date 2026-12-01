#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx58c6rt-qjoivd====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx58c6rt-qjoivd exit=${code}====="
exit "$code"
