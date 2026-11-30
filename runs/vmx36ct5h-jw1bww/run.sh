#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx36ct5h-jw1bww====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx36ct5h-jw1bww exit=${code}====="
exit "$code"
