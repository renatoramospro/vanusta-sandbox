#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeb5rfe-tlxaob====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeb5rfe-tlxaob exit=${code}====="
exit "$code"
