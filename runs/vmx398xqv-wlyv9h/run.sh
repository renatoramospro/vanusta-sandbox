#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx398xqv-wlyv9h====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'oasdiff'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx398xqv-wlyv9h exit=${code}====="
exit "$code"
