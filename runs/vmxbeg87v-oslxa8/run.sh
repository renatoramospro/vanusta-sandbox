#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbeg87v-oslxa8====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbeg87v-oslxa8 exit=${code}====="
exit "$code"
