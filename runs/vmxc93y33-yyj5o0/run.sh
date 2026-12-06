#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc93y33-yyj5o0====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc93y33-yyj5o0 exit=${code}====="
exit "$code"
