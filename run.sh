#!/bin/sh

set -eu

cd "$(dirname "$0")"

case "$(uname -s):$(uname -m)" in
    Darwin:arm64)
        GAME="bin/ReactionGame-macos-arm64"
        ;;
    Darwin:x86_64)
        GAME="bin/ReactionGame-macos-x64"
        ;;
    Linux:x86_64)
        GAME="bin/ReactionGame-linux-x64"
        ;;
    *)
        echo "Unsupported operating system or architecture."
        exit 1
        ;;
esac

if [ ! -x "$GAME" ]; then
    echo "Game executable missing or not executable: $GAME"
    exit 1
fi

exec "$GAME"