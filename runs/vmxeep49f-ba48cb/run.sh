#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeep49f-ba48cb====="
(
  set -e
  python 'poc_analyzer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeep49f-ba48cb exit=${code}====="
exit "$code"
