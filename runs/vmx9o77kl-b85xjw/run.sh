#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9o77kl-b85xjw====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9o77kl-b85xjw exit=${code}====="
exit "$code"
