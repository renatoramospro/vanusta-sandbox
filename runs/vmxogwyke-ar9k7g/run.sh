#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxogwyke-ar9k7g====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxogwyke-ar9k7g exit=${code}====="
exit "$code"
