#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc0r399-rdfys7====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc0r399-rdfys7 exit=${code}====="
exit "$code"
