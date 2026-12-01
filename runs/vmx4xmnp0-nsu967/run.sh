#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4xmnp0-nsu967====="
(
  set -e
  python 'serializer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4xmnp0-nsu967 exit=${code}====="
exit "$code"
