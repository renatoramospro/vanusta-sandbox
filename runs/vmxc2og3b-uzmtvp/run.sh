#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc2og3b-uzmtvp====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc2og3b-uzmtvp exit=${code}====="
exit "$code"
