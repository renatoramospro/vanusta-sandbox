#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxja8qet-ey66d6====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxja8qet-ey66d6 exit=${code}====="
exit "$code"
