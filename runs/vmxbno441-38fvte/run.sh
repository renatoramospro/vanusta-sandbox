#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbno441-38fvte====="
(
  set -e
  python 'matchmaking_security.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbno441-38fvte exit=${code}====="
exit "$code"
