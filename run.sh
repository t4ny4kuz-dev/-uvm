#!/bin/sh
tool="$1"
shift
exec python3 "$(dirname "$0")/src/$tool.py" "$@"
