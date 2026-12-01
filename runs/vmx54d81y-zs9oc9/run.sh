#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx54d81y-zs9oc9====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx54d81y-zs9oc9 exit=${code}====="
exit "$code"
