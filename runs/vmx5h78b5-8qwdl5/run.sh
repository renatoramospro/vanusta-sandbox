#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5h78b5-8qwdl5====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5h78b5-8qwdl5 exit=${code}====="
exit "$code"
