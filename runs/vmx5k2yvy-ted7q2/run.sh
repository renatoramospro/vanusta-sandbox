#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5k2yvy-ted7q2====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5k2yvy-ted7q2 exit=${code}====="
exit "$code"
