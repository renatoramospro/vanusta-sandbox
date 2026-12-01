#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx50aqmo-w4btod====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx50aqmo-w4btod exit=${code}====="
exit "$code"
