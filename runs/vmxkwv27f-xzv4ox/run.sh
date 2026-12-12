#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkwv27f-xzv4ox====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkwv27f-xzv4ox exit=${code}====="
exit "$code"
