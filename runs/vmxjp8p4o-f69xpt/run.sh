#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjp8p4o-f69xpt====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjp8p4o-f69xpt exit=${code}====="
exit "$code"
