#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx43mqhi-s63nb0====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx43mqhi-s63nb0 exit=${code}====="
exit "$code"
