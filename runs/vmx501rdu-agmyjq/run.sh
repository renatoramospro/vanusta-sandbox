#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx501rdu-agmyjq====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx501rdu-agmyjq exit=${code}====="
exit "$code"
