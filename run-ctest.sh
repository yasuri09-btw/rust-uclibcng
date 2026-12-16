#!/usr/bin/env bash
# run libc-test's ctest suite for x86_64 uClibc-ng
set -euo pipefail
R="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$R/env.sh"
S="$R/toolchain/own/x86_64-linux-uclibc/sysroot"
# build std once through the hello crate, then collect core for macro expansion
(cd "$R/hello" && cargo build)
export EXPAND_SYSROOT="$R/target/expand-sysroot"
lib="$EXPAND_SYSROOT/lib/rustlib/x86_64-unknown-linux-uclibc/lib"
rm -rf "$EXPAND_SYSROOT"; mkdir -p "$lib"
find "$R/hello/target/x86_64-unknown-linux-uclibc/debug/build" \( -name 'libcore-*.rlib' -o -name 'libcompiler_builtins-*.rlib' \) -exec cp {} "$lib" \;
export RUSTC="$R/tools/rustc-unstable"
export RUST_TARGET_PATH="$R/targets"
export RUSTFLAGS="-C target-cpu=x86-64-v3 -C link-arg=-Wl,--dynamic-linker=$S/lib/ld64-uClibc.so.0 -C link-arg=-Wl,-rpath,$S/lib:$S/usr/lib"
cd "$R/libc-repo"
cargo test -p libc-test --test ctest "$@"
