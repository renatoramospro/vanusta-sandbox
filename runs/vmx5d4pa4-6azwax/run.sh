#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5d4pa4-6azwax====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5d4pa4-6azwax exit=${code}====="
exit "$code"
