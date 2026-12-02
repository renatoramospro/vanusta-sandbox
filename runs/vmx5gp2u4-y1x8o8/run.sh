#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5gp2u4-y1x8o8====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5gp2u4-y1x8o8 exit=${code}====="
exit "$code"
