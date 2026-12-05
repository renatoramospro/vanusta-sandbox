#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxap2bm4-d05m4v====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxap2bm4-d05m4v exit=${code}====="
exit "$code"
