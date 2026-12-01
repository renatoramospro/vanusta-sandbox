#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3yux83-y1cz51====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3yux83-y1cz51 exit=${code}====="
exit "$code"
