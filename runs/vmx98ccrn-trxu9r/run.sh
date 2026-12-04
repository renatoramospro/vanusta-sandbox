#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx98ccrn-trxu9r====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx98ccrn-trxu9r exit=${code}====="
exit "$code"
