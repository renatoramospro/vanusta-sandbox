#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxatryax-cbzza5====="
(
  set -e
  python 'integrity_check.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxatryax-cbzza5 exit=${code}====="
exit "$code"
