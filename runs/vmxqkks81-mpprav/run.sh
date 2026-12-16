#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqkks81-mpprav====="
(
  set -e
  python 'analyzer_v2.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqkks81-mpprav exit=${code}====="
exit "$code"
