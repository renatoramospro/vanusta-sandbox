#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxa79de4-upiw5u====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxa79de4-upiw5u exit=${code}====="
exit "$code"
