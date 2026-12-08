#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxefnv3a-cpe3w6====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxefnv3a-cpe3w6 exit=${code}====="
exit "$code"
