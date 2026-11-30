#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2z4bgx-3pf1xq====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2z4bgx-3pf1xq exit=${code}====="
exit "$code"
