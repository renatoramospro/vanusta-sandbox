#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxaydxc1-sf8tgu====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxaydxc1-sf8tgu exit=${code}====="
exit "$code"
