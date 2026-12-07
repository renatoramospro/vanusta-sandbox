#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcljfno-av8vix====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcljfno-av8vix exit=${code}====="
exit "$code"
