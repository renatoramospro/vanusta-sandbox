#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpc3rq8-u7bvta====="
(
  set -e
  python 'vm.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpc3rq8-u7bvta exit=${code}====="
exit "$code"
