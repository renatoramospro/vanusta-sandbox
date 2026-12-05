#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxanvq03-i6twc0====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxanvq03-i6twc0 exit=${code}====="
exit "$code"
