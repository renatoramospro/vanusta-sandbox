#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc20wt0-l9sz20====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc20wt0-l9sz20 exit=${code}====="
exit "$code"
