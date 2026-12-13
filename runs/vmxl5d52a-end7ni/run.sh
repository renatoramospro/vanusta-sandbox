#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl5d52a-end7ni====="
(
  set -e
  python 'bplus_tree.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl5d52a-end7ni exit=${code}====="
exit "$code"
