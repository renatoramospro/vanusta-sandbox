#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3354ci-rl2jx1====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3354ci-rl2jx1 exit=${code}====="
exit "$code"
