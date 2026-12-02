#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5jh2a3-dqagfy====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5jh2a3-dqagfy exit=${code}====="
exit "$code"
