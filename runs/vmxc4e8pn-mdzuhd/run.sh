#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc4e8pn-mdzuhd====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc4e8pn-mdzuhd exit=${code}====="
exit "$code"
