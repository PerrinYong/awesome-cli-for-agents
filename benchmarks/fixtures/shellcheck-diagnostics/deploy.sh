#!/usr/bin/env bash
APP_DIR=$1
cd $APP_DIR
export BUILD_SHA=$(git rev-parse HEAD)
FILES=`ls *.py`
for f in $FILES; do
  grep -q TODO $f
  if [ $? -eq 0 ]; then
    echo "Found in "$f
  fi
done
