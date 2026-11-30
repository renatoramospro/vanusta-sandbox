#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx352rwh-896ykf====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx352rwh-896ykf exit=${code}====="
exit "$code"
