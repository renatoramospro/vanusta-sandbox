#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxamddzd-vgg2de====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxamddzd-vgg2de exit=${code}====="
exit "$code"
