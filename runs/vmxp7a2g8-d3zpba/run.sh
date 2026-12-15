#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp7a2g8-d3zpba====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp7a2g8-d3zpba exit=${code}====="
exit "$code"
