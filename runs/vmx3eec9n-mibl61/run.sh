#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3eec9n-mibl61====="
(
  set -e
  python 'lineage_tracker.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3eec9n-mibl61 exit=${code}====="
exit "$code"
