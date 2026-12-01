#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4lp21p-a4a1bj====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4lp21p-a4a1bj exit=${code}====="
exit "$code"
