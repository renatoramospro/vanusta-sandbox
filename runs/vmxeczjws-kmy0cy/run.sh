#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeczjws-kmy0cy====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeczjws-kmy0cy exit=${code}====="
exit "$code"
