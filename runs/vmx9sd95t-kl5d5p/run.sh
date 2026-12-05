#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9sd95t-kl5d5p====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9sd95t-kl5d5p exit=${code}====="
exit "$code"
