#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3bi6rn-goh8tr====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'jsonschema'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3bi6rn-goh8tr exit=${code}====="
exit "$code"
