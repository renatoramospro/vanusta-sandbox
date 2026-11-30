#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx39ktta-1l1haa====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx39ktta-1l1haa exit=${code}====="
exit "$code"
