#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgpbwf0-mapp82====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgpbwf0-mapp82 exit=${code}====="
exit "$code"
