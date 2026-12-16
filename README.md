# rust-uclibcng

porting rust std to x86_64 uClibc-ng, for haswell through alder lake.

- rust 1.100.0 (local bootstrap build), see env.sh
- own toolchain in toolchain/own (uClibc-ng 1.0.60, gcc 16.2.0, binutils 2.47, linux headers 7.3.9, baseline x86-64)
- targets/x86_64-unknown-linux-uclibc.json: draft spec, derived from the gnu one
- buildroot/configs/: the config bootlin built the toolchain with

the upstream spec stays at baseline x86-64. x86-64-v3 is set in .cargo/config.toml,
though the toolchain sysroot is built for baseline x86-64.

## upstreaming

code here was drafted with AI. check rust-lang/rust's LLM policy before sending
anything: disclose it, line up a reviewer first, and write PR text yourself.

## rebuilding what isn't in git

`libc-repo/` is rust-lang/libc at tag 0.2.189 with both patches applied:

    git clone --branch 0.2.189 https://github.com/rust-lang/libc libc-repo
    git -C libc-repo apply ../patches/libc-x86_64-uclibc.patch ../patches/libc-test-uclibc.patch

`toolchain/own` was built by hand from binutils, linux headers, gcc and uClibc-ng.
