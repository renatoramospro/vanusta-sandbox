#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3ez847-yphykc====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3ez847-yphykc exit=${code}====="
exit "$code"
