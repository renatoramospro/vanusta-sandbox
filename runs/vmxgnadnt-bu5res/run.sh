#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgnadnt-bu5res====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgnadnt-bu5res exit=${code}====="
exit "$code"
