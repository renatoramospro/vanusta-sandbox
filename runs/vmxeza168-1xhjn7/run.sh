#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeza168-1xhjn7====="
(
  set -e
  python 'detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeza168-1xhjn7 exit=${code}====="
exit "$code"
