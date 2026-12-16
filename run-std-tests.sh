#!/usr/bin/env bash
# run std's integration tests on x86_64 uClibc-ng
set -euo pipefail
R="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$R/env.sh"
S="$R/toolchain/own/x86_64-linux-uclibc/sysroot"
export RUSTFLAGS="-C target-cpu=x86-64-v3 -C link-arg=-Wl,--dynamic-linker=$S/lib/ld64-uClibc.so.0 -C link-arg=-Wl,-rpath,$S/lib:$S/usr/lib"
cd "$R/std-tests"
cargo test -Zbuild-std=std,panic_unwind,panic_abort,test "$@"
