#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxriz4lz-vosvrt====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxriz4lz-vosvrt exit=${code}====="
exit "$code"
