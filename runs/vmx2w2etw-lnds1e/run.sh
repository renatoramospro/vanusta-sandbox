#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2w2etw-lnds1e====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2w2etw-lnds1e exit=${code}====="
exit "$code"
