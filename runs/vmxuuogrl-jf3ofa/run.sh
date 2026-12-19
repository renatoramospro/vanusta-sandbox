#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxuuogrl-jf3ofa====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxuuogrl-jf3ofa exit=${code}====="
exit "$code"
