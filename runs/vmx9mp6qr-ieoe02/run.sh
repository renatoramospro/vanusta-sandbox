#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9mp6qr-ieoe02====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9mp6qr-ieoe02 exit=${code}====="
exit "$code"
