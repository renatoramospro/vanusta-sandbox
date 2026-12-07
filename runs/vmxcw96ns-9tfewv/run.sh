#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcw96ns-9tfewv====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcw96ns-9tfewv exit=${code}====="
exit "$code"
