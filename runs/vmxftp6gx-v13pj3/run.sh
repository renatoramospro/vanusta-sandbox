#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxftp6gx-v13pj3====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxftp6gx-v13pj3 exit=${code}====="
exit "$code"
