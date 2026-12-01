#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx50qdwy-mjgybk====="
(
  set -e
  python 'validator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx50qdwy-mjgybk exit=${code}====="
exit "$code"
