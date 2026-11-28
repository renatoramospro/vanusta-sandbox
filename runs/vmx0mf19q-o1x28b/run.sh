#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx0mf19q-o1x28b====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx0mf19q-o1x28b exit=${code}====="
exit "$code"
