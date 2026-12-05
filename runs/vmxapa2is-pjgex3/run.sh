#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxapa2is-pjgex3====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxapa2is-pjgex3 exit=${code}====="
exit "$code"
