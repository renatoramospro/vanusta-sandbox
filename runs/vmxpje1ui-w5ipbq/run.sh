#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpje1ui-w5ipbq====="
(
  set -e
  python 'jit_real.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpje1ui-w5ipbq exit=${code}====="
exit "$code"
