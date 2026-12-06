#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbstkky-xgxewa====="
(
  set -e
  python 'loot_box_server.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbstkky-xgxewa exit=${code}====="
exit "$code"
