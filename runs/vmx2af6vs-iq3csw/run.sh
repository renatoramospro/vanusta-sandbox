#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2af6vs-iq3csw====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2af6vs-iq3csw exit=${code}====="
exit "$code"
