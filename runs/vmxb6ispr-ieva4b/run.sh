#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb6ispr-ieva4b====="
(
  set -e
  python 'pipeline_secure_v2.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb6ispr-ieva4b exit=${code}====="
exit "$code"
