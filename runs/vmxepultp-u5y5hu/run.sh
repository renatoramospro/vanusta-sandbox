#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxepultp-u5y5hu====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxepultp-u5y5hu exit=${code}====="
exit "$code"
