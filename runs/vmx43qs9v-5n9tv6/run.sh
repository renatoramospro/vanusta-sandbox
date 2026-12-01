#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx43qs9v-5n9tv6====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx43qs9v-5n9tv6 exit=${code}====="
exit "$code"
