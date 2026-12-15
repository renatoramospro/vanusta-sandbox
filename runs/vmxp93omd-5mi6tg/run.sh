#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp93omd-5mi6tg====="
(
  set -e
  python 'jit_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp93omd-5mi6tg exit=${code}====="
exit "$code"
