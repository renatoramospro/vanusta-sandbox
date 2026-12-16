#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxplyoks-en2308====="
(
  set -e
  python 'deopt_demo.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxplyoks-en2308 exit=${code}====="
exit "$code"
