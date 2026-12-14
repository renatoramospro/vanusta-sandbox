#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnp23j6-qk5jc0====="
(
  set -e
  python 'infer_hm_complete.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnp23j6-qk5jc0 exit=${code}====="
exit "$code"
