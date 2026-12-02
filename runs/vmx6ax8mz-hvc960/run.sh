#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx6ax8mz-hvc960====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx6ax8mz-hvc960 exit=${code}====="
exit "$code"
