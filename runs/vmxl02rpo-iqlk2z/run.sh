#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl02rpo-iqlk2z====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl02rpo-iqlk2z exit=${code}====="
exit "$code"
