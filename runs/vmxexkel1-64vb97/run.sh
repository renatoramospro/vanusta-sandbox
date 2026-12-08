#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxexkel1-64vb97====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxexkel1-64vb97 exit=${code}====="
exit "$code"
