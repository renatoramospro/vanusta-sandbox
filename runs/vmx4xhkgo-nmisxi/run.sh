#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4xhkgo-nmisxi====="
(
  set -e
  python 'serializer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4xhkgo-nmisxi exit=${code}====="
exit "$code"
