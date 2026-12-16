# source this from bash: . ./env.sh
export PATH="$HOME/bootstrapping-rust-from-ocaml/artifacts/releases/1.100.0/bin:$PATH"
# 1.100.0 is a stable build; this unlocks build-std and json target specs
export RUSTC_BOOTSTRAP=1
# build std from the project's patched copy, which uses ./libc
export __CARGO_TESTS_ONLY_SRC_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/library"
