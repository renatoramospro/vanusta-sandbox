#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp8s350-p9yd4d====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp8s350-p9yd4d exit=${code}====="
exit "$code"
