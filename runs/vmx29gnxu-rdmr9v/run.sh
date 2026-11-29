#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx29gnxu-rdmr9v====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx29gnxu-rdmr9v exit=${code}====="
exit "$code"
