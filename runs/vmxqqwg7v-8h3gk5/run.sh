#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqqwg7v-8h3gk5====="
(
  set -e
  python 'cost_model.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqqwg7v-8h3gk5 exit=${code}====="
exit "$code"
