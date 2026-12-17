#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr7u5hh-icumio====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr7u5hh-icumio exit=${code}====="
exit "$code"
