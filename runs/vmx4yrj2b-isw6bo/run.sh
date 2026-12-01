#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4yrj2b-isw6bo====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4yrj2b-isw6bo exit=${code}====="
exit "$code"
