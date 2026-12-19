#!/bin/bash
# Everything that has to pass. CASES sets how many random texts the last step tries.
set -euo pipefail
cd "$(dirname "$0")/.."
oracle=${XDG_CACHE_HOME:-$HOME/.cache}/coiltile-oracle

python3 ci/check_policy.py
bazel build //...   # checks every proof
bazel test //...
cargo build --quiet --release --locked --manifest-path tests/oracle/Cargo.toml --target-dir "$oracle"
python3 tests/differential.py --cases "${CASES:-5000}" --oracle "$oracle/release/qr-oracle" \
  "$(bazel info bazel-bin)/cli/coiltile_cli"
