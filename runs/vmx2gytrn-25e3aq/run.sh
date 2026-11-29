#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2gytrn-25e3aq====="
(
  set -e
  python 'stream_processor_final.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2gytrn-25e3aq exit=${code}====="
exit "$code"
