#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgo5cti-n63vch====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgo5cti-n63vch exit=${code}====="
exit "$code"
