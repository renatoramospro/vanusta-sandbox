#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2c8xsl-g8b4eb====="
(
  set -e
  python 'consistent_hash.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2c8xsl-g8b4eb exit=${code}====="
exit "$code"
