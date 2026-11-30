#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3wvi9b-kvjlef====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3wvi9b-kvjlef exit=${code}====="
exit "$code"
