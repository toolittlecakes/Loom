set -uo pipefail
root=$PWD; out=$(dirname $root)/out; mkdir -p $out
export CARGO_PROFILE_RELEASE_DEBUG=false
(cd rust && CARGO_TARGET_DIR=$out/rust cargo build --release -p loom-bridge -p loom-physics-ffi && CARGO_TARGET_DIR=$out/rust cargo build --release -p loom-runtime --example proof-session) & rust=$!
(cd Devkit/gpui && cargo rustc --release --locked --lib --crate-type cdylib --features capture --message-format=json-render-diagnostics -- -C link-arg=-Wl,-soname,libloom_gpui.so | python3 ../desktop/package-library.py libloom_gpui.so) > $out/gpui.path & desktop=$!
wait $rust || exit 1; wait $desktop || exit 1
gpui=$(tail -1 $out/gpui.path); echo "GPUI $gpui"
export LOOM_RUST_LIBRARY=$out/rust/release LOOM_PHYSICS_LIBRARY=$out/rust/release LOOM_HOST_LIBRARY=$gpui LOOM_PORTABLE=1 LOOM_RUNTIME_PROOF=1 LOOM_PIXEL_PROOF=1
build() { swift build -c release --scratch-path $out/swift --product loom-runtime-record -Xlinker -L$gpui -Xlinker -lloom_gpui -Xlinker -rpath -Xlinker $gpui > $out/swift.log 2>&1 && return 0; grep -A6 "error" $out/swift.log | head -80; tail -5 $out/swift.log; return 1; }
build || exit 1
cd $(dirname $root) && find out/swift/release/ -maxdepth 1 \( -name loom-runtime-record -o -name "*.resources" -o -name "*.so" \) > pack
find ${gpui#$PWD/} -maxdepth 1 -name "*.so" >> pack; find out/rust/release -maxdepth 1 \( -name "*.so" -o -name "*.a" \) >> pack
readlink -f out/swift/release; ldd out/swift/release/loom-runtime-record | grep -i "loom\|not found"; cat pack; tar czhf recorder.tgz -T pack; ls -la recorder.tgz
