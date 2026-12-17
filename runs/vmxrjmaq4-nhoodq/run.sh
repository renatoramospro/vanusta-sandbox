#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrjmaq4-nhoodq====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrjmaq4-nhoodq exit=${code}====="
exit "$code"
