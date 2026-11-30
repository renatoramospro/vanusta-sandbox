#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3e0gsb-i0lzrd====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3e0gsb-i0lzrd exit=${code}====="
exit "$code"
