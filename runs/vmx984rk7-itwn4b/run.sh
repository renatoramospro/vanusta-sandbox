#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx984rk7-itwn4b====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx984rk7-itwn4b exit=${code}====="
exit "$code"
