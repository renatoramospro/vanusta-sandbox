#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxckofb8-6ap40v====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxckofb8-6ap40v exit=${code}====="
exit "$code"
