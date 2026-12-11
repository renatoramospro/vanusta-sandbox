#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxiosrsj-sxk33p====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxiosrsj-sxk33p exit=${code}====="
exit "$code"
