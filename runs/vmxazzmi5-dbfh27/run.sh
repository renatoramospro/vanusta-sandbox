#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxazzmi5-dbfh27====="
(
  set -e
  python 'main_revised.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxazzmi5-dbfh27 exit=${code}====="
exit "$code"
