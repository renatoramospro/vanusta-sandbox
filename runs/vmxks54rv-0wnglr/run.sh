#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxks54rv-0wnglr====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxks54rv-0wnglr exit=${code}====="
exit "$code"
