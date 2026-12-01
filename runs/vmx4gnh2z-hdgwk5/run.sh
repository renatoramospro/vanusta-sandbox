#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4gnh2z-hdgwk5====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4gnh2z-hdgwk5 exit=${code}====="
exit "$code"
