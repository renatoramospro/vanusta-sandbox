#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx452xgu-azdbhf====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx452xgu-azdbhf exit=${code}====="
exit "$code"
