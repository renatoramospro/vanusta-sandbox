#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2gp0fh-lmheyh====="
(
  set -e
  python 'stream_processor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2gp0fh-lmheyh exit=${code}====="
exit "$code"
