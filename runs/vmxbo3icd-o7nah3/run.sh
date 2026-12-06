#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbo3icd-o7nah3====="
(
  set -e
  python 'matchmaking_security.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbo3icd-o7nah3 exit=${code}====="
exit "$code"
