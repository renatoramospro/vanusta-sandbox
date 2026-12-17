#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr7ei8m-ra0ijk====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr7ei8m-ra0ijk exit=${code}====="
exit "$code"
