#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4rwmz2-2484gq====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4rwmz2-2484gq exit=${code}====="
exit "$code"
