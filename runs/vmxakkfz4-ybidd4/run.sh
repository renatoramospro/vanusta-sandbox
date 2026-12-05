#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxakkfz4-ybidd4====="
(
  set -e
  python 'server_verifier.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxakkfz4-ybidd4 exit=${code}====="
exit "$code"
