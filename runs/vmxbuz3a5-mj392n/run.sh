#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbuz3a5-mj392n====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'cryptography'
  python 'update_client.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbuz3a5-mj392n exit=${code}====="
exit "$code"
