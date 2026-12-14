#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnoqibp-s3bplf====="
(
  set -e
  python 'infer_hm_complete.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnoqibp-s3bplf exit=${code}====="
exit "$code"
