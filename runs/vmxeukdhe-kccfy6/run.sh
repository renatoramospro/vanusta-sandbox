#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeukdhe-kccfy6====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeukdhe-kccfy6 exit=${code}====="
exit "$code"
