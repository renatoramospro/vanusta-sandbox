#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxa246s3-z295t6====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxa246s3-z295t6 exit=${code}====="
exit "$code"
