# Rust из проверяемой ветки против готовой записывающей программы на Swift (ref/recorder.sh, коммит 131a21b24)
set -uo pipefail
root=$PWD; out=$(dirname $root)/out; mkdir -p $out
export CARGO_PROFILE_RELEASE_DEBUG=false LOOM_PORTABLE=1 LOOM_RUNTIME_PROOF=1 LOOM_PIXEL_PROOF=1 TG_RUST_UI_PAGES=0
recorder=$(dirname $root)/ref/out/swift/release/loom-runtime-record; [ -x $recorder ] || { echo "error: no recorder"; exit 1; }
ldd $recorder | grep "not found" && { echo "error: recorder without its libraries"; exit 1; }
(cd rust && CARGO_TARGET_DIR=$out/rust cargo build --release -p loom-runtime --example proof-session 2>&1 | grep -A12 "^error\|Finished") & session=$!
(sed 's/"--offline", //' rust/runtime-proof/native/build.py > rust/runtime-proof/native/build_online.py; CARGO_TARGET_DIR=$out/native-target python3 -B rust/runtime-proof/native/build_online.py $out/native 2>&1 | grep -A12 "^error\|Finished") & native=$!
wait $session; wait $native
native=$out/native-target/release/loom-proof-pixels; [ -x $native ] || { echo "error: no native painter"; exit 1; }; echo "NATIVE $native"
export VK_DRIVER_FILES=$(ls /usr/share/vulkan/icd.d/lvp_icd*.json | head -1); echo "VULKAN $VK_DRIVER_FILES"
xvfb-run -a -s '-screen 0 1280x1024x24' bash ci-pages/compare.sh $recorder $out/rust/release/examples/proof-session "$native"
