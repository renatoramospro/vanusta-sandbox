#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4lemr9-fzxkh8====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4lemr9-fzxkh8 exit=${code}====="
exit "$code"
