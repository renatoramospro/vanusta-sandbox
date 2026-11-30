#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3btu2p-s0pcjn====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest 'jsonschema'
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3btu2p-s0pcjn exit=${code}====="
exit "$code"
