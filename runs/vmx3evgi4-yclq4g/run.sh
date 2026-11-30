#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3evgi4-yclq4g====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3evgi4-yclq4g exit=${code}====="
exit "$code"
