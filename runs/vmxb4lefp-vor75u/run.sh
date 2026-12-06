#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb4lefp-vor75u====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb4lefp-vor75u exit=${code}====="
exit "$code"
