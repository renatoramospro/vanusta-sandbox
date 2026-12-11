#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj7vsqt-e97jbl====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj7vsqt-e97jbl exit=${code}====="
exit "$code"
