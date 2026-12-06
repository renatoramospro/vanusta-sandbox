#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbu058z-tcjr4j====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'cryptography'
  python 'update_client.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbu058z-tcjr4j exit=${code}====="
exit "$code"
