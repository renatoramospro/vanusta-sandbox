#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3635cn-c9h7qt====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3635cn-c9h7qt exit=${code}====="
exit "$code"
