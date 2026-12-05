#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxamx2yt-2b8f1v====="
(
  set -e
  python 'integrity_check.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxamx2yt-2b8f1v exit=${code}====="
exit "$code"
