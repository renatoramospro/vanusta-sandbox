#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx540n2r-s7eelv====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx540n2r-s7eelv exit=${code}====="
exit "$code"
