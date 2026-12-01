#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3yr2qg-lht07u====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3yr2qg-lht07u exit=${code}====="
exit "$code"
