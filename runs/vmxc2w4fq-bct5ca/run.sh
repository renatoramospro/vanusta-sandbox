#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc2w4fq-bct5ca====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc2w4fq-bct5ca exit=${code}====="
exit "$code"
