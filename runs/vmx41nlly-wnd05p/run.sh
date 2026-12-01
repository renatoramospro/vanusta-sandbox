#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx41nlly-wnd05p====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'jsonschema'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx41nlly-wnd05p exit=${code}====="
exit "$code"
