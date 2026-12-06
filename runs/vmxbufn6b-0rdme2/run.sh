#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbufn6b-0rdme2====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'cryptography'
  python 'update_client.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbufn6b-0rdme2 exit=${code}====="
exit "$code"
