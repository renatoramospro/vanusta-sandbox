#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2ybft2-qe2wab====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2ybft2-qe2wab exit=${code}====="
exit "$code"
