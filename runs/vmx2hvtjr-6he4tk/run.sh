#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2hvtjr-6he4tk====="
(
  set -e
  python 'huffman_codec.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2hvtjr-6he4tk exit=${code}====="
exit "$code"
