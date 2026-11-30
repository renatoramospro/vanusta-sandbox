#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2zthzy-c3au69====="
(
  set -e
  python 'poc_fl.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2zthzy-c3au69 exit=${code}====="
exit "$code"
