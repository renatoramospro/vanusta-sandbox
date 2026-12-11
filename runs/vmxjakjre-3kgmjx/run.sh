#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjakjre-3kgmjx====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjakjre-3kgmjx exit=${code}====="
exit "$code"
