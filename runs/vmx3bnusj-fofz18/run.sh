#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3bnusj-fofz18====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'jsonschema'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3bnusj-fofz18 exit=${code}====="
exit "$code"
