#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxhkpt9f-rildkh====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxhkpt9f-rildkh exit=${code}====="
exit "$code"
