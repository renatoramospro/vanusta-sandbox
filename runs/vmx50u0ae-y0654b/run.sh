#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx50u0ae-y0654b====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'jsonschema'
  python 'validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx50u0ae-y0654b exit=${code}====="
exit "$code"
