#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxewx22a-98kh7o====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxewx22a-98kh7o exit=${code}====="
exit "$code"
