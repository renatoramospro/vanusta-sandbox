#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc8sbx6-exfqab====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc8sbx6-exfqab exit=${code}====="
exit "$code"
