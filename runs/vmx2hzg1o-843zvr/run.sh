#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2hzg1o-843zvr====="
(
  set -e
  python 'huffman_codec.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2hzg1o-843zvr exit=${code}====="
exit "$code"
