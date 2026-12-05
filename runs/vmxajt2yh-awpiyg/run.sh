#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxajt2yh-awpiyg====="
(
  set -e
  python 'server_logic.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxajt2yh-awpiyg exit=${code}====="
exit "$code"
