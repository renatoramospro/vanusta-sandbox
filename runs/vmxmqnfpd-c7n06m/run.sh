#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxmqnfpd-c7n06m====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxmqnfpd-c7n06m exit=${code}====="
exit "$code"
