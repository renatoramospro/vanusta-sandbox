#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx0py0ka-gobffe====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx0py0ka-gobffe exit=${code}====="
exit "$code"
