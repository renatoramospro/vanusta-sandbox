#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3x5bri-qnn4hk====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'jsonschema'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3x5bri-qnn4hk exit=${code}====="
exit "$code"
