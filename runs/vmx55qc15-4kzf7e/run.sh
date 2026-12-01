#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx55qc15-4kzf7e====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx55qc15-4kzf7e exit=${code}====="
exit "$code"
