#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5ceq8w-dpn1bc====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5ceq8w-dpn1bc exit=${code}====="
exit "$code"
