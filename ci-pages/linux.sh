set -uo pipefail
root=$PWD; out=$(dirname $root)/out; mkdir -p $out
export CARGO_PROFILE_RELEASE_DEBUG=false
python3 ci-pages/fresh.py $out || exit 1
(cd rust && CARGO_TARGET_DIR=$out/rust cargo build --release -p loom-bridge -p loom-physics-ffi && CARGO_TARGET_DIR=$out/rust cargo build --release -p loom-runtime --example proof-session) & rust=$!
(cd Devkit/gpui && cargo rustc --release --locked --lib --crate-type cdylib --features capture --message-format=json-render-diagnostics -- -C link-arg=-Wl,-soname,libloom_gpui.so | python3 ../desktop/package-library.py libloom_gpui.so) > $out/gpui.path & desktop=$!
wait $rust || exit 1; wait $desktop || exit 1
gpui=$(tail -1 $out/gpui.path); echo "GPUI $gpui"
export LOOM_RUST_LIBRARY=$out/rust/release LOOM_PHYSICS_LIBRARY=$out/rust/release LOOM_HOST_LIBRARY=$gpui LOOM_PORTABLE=1 LOOM_RUNTIME_PROOF=1 LOOM_PIXEL_PROOF=1
build() { swift build -c release --scratch-path $out/swift --product loom-runtime-record -Xlinker -L$gpui -Xlinker -lloom_gpui -Xlinker -rpath -Xlinker $gpui > $out/swift.log 2>&1 && return 0; grep -A6 "error" $out/swift.log | head -80; tail -5 $out/swift.log; return 1; }
recorder=$(ls $out/swift/release/loom-runtime-record 2>/dev/null); ([ -f $out/swift/keep-recorder ] && [ -n "$recorder" ] && echo 'RECORDER kept' || build || { echo "NO PIXELS IN SWIFT"; LOOM_PIXEL_PROOF=0 build; }) & swift=$!
(sed 's/"--offline", //' rust/runtime-proof/native/build.py > rust/runtime-proof/native/build_online.py; CARGO_TARGET_DIR=$gpui/../ python3 -B rust/runtime-proof/native/build_online.py $out/native 2>&1 | grep -A12 "^error\|Finished") & adapter=$!
wait $swift || exit 1; wait $adapter
mv $out/rust/manifest.next $out/rust/manifest.json
native=$(ls $gpui/loom-proof-pixels $gpui/../release/loom-proof-pixels 2>/dev/null | head -1); echo "NATIVE $native"
export VK_DRIVER_FILES=$(ls /usr/share/vulkan/icd.d/lvp_icd*.json | head -1); echo "VULKAN $VK_DRIVER_FILES"
xvfb-run -a -s '-screen 0 1280x1024x24' bash ci-pages/compare.sh $out/swift/release/loom-runtime-record $out/rust/release/examples/proof-session "$native"
