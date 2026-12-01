#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx53dl7z-izbjxe====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx53dl7z-izbjxe exit=${code}====="
exit "$code"
