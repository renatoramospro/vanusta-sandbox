#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2c555c-kfjcno====="
(
  set -e
  python 'consistent_hash.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2c555c-kfjcno exit=${code}====="
exit "$code"
