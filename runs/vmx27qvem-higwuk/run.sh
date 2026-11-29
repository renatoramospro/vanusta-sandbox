#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx27qvem-higwuk====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx27qvem-higwuk exit=${code}====="
exit "$code"
