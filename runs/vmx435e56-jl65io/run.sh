#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx435e56-jl65io====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx435e56-jl65io exit=${code}====="
exit "$code"
