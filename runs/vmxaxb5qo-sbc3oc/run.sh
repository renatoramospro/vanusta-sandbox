#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxaxb5qo-sbc3oc====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxaxb5qo-sbc3oc exit=${code}====="
exit "$code"
