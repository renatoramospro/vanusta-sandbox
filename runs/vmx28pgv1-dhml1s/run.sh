#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx28pgv1-dhml1s====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx28pgv1-dhml1s exit=${code}====="
exit "$code"
