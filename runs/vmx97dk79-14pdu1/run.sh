#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx97dk79-14pdu1====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx97dk79-14pdu1 exit=${code}====="
exit "$code"
