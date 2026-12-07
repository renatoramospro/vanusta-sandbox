#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxco7ol3-qmgdnz====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxco7ol3-qmgdnz exit=${code}====="
exit "$code"
