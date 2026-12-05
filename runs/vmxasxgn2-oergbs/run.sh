#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxasxgn2-oergbs====="
(
  set -e
  python 'main_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxasxgn2-oergbs exit=${code}====="
exit "$code"
