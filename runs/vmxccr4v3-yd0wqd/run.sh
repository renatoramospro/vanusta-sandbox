#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxccr4v3-yd0wqd====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxccr4v3-yd0wqd exit=${code}====="
exit "$code"
