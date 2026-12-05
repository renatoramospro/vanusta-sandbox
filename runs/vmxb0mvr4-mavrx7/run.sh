#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb0mvr4-mavrx7====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb0mvr4-mavrx7 exit=${code}====="
exit "$code"
