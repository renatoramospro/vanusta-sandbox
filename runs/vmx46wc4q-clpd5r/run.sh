#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx46wc4q-clpd5r====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx46wc4q-clpd5r exit=${code}====="
exit "$code"
