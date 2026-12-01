#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx41hn2f-yd4ir9====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'jsonschema'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx41hn2f-yd4ir9 exit=${code}====="
exit "$code"
