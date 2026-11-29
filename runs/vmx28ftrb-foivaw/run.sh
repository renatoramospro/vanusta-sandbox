#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx28ftrb-foivaw====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx28ftrb-foivaw exit=${code}====="
exit "$code"
