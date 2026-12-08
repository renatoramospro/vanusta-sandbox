#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeovknz-s8jizm====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeovknz-s8jizm exit=${code}====="
exit "$code"
