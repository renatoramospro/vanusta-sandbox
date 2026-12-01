#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4nu0tg-xfrgka====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4nu0tg-xfrgka exit=${code}====="
exit "$code"
