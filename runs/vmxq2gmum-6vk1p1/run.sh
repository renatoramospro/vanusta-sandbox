#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq2gmum-6vk1p1====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq2gmum-6vk1p1 exit=${code}====="
exit "$code"
