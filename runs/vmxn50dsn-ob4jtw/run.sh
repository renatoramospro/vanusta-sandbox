#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxn50dsn-ob4jtw====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxn50dsn-ob4jtw exit=${code}====="
exit "$code"
