#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx505wa9-695umr====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx505wa9-695umr exit=${code}====="
exit "$code"
