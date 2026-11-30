#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3wzcfp-dxdar1====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'jsonschema'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3wzcfp-dxdar1 exit=${code}====="
exit "$code"
