#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx42o0mj-tw4c7o====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx42o0mj-tw4c7o exit=${code}====="
exit "$code"
