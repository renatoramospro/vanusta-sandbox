#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxaq8uh0-jdo7xc====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxaq8uh0-jdo7xc exit=${code}====="
exit "$code"
