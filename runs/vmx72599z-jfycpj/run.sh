#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx72599z-jfycpj====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx72599z-jfycpj exit=${code}====="
exit "$code"
