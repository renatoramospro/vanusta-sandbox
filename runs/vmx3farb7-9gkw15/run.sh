#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3farb7-9gkw15====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3farb7-9gkw15 exit=${code}====="
exit "$code"
