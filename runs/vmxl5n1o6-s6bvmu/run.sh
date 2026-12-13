#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl5n1o6-s6bvmu====="
(
  set -e
  python 'bplus_tree_persistent.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl5n1o6-s6bvmu exit=${code}====="
exit "$code"
