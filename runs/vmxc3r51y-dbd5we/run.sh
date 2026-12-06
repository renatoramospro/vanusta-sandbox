#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc3r51y-dbd5we====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc3r51y-dbd5we exit=${code}====="
exit "$code"
