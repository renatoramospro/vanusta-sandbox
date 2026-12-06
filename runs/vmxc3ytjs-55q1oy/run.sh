#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc3ytjs-55q1oy====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc3ytjs-55q1oy exit=${code}====="
exit "$code"
