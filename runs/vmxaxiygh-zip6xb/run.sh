#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxaxiygh-zip6xb====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxaxiygh-zip6xb exit=${code}====="
exit "$code"
