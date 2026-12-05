#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxaln00i-0b3jdk====="
(
  set -e
  python 'rate_limiter.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxaln00i-0b3jdk exit=${code}====="
exit "$code"
