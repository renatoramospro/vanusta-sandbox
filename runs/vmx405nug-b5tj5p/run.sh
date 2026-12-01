#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx405nug-b5tj5p====="
(
  set -e
  python 'health_checker_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx405nug-b5tj5p exit=${code}====="
exit "$code"
