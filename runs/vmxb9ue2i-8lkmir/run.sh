#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb9ue2i-8lkmir====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb9ue2i-8lkmir exit=${code}====="
exit "$code"
