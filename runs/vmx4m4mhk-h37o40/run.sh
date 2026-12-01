#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4m4mhk-h37o40====="
(
  set -e
  python 'async_communication.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4m4mhk-h37o40 exit=${code}====="
exit "$code"
