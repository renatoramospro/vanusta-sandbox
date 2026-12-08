#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxemqecs-rmfd44====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxemqecs-rmfd44 exit=${code}====="
exit "$code"
