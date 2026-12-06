#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc9fiah-5kg4yw====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc9fiah-5kg4yw exit=${code}====="
exit "$code"
