#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx539l3g-8gtdjx====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx539l3g-8gtdjx exit=${code}====="
exit "$code"
