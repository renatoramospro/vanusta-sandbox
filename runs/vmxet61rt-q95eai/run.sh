#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxet61rt-q95eai====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxet61rt-q95eai exit=${code}====="
exit "$code"
