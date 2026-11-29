#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx28vbju-rawrdv====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx28vbju-rawrdv exit=${code}====="
exit "$code"
