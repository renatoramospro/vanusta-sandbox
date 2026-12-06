#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbdp5qu-ixdh9p====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbdp5qu-ixdh9p exit=${code}====="
exit "$code"
