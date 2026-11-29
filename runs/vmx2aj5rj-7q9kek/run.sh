#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2aj5rj-7q9kek====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2aj5rj-7q9kek exit=${code}====="
exit "$code"
