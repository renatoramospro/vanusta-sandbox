#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb75zcr-r6pe76====="
(
  set -e
  python 'pipeline_secure_v3.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb75zcr-r6pe76 exit=${code}====="
exit "$code"
