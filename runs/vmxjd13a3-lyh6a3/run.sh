#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjd13a3-lyh6a3====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjd13a3-lyh6a3 exit=${code}====="
exit "$code"
