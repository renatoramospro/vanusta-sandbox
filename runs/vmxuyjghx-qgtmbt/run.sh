#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxuyjghx-qgtmbt====="
(
  set -e
  python 'cha_engine_fixed.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxuyjghx-qgtmbt exit=${code}====="
exit "$code"
