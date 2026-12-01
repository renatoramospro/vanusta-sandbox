#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4ev8a0-glilpi====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4ev8a0-glilpi exit=${code}====="
exit "$code"
