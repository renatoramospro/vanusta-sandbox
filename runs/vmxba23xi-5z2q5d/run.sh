#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxba23xi-5z2q5d====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxba23xi-5z2q5d exit=${code}====="
exit "$code"
