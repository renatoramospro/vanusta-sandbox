#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx50haux-n3cylo====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx50haux-n3cylo exit=${code}====="
exit "$code"
