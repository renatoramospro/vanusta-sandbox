#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbe4oz2-3ws19l====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbe4oz2-3ws19l exit=${code}====="
exit "$code"
