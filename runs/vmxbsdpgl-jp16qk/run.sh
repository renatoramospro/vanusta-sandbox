#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbsdpgl-jp16qk====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbsdpgl-jp16qk exit=${code}====="
exit "$code"
