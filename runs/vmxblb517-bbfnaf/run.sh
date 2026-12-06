#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxblb517-bbfnaf====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxblb517-bbfnaf exit=${code}====="
exit "$code"
