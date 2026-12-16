#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpsluvi-slx1mw====="
(
  set -e
  python 'canary_secure.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpsluvi-slx1mw exit=${code}====="
exit "$code"
