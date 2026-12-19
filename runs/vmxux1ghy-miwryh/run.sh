#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxux1ghy-miwryh====="
(
  set -e
  python 'cse_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxux1ghy-miwryh exit=${code}====="
exit "$code"
