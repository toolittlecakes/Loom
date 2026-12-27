set -uo pipefail
root=$PWD; out=$(dirname $root)/out; mkdir -p $out/libs
export CARGO_PROFILE_RELEASE_DEBUG=false
python3 ci-pages/fresh.py $out || exit 1
(cd rust && CARGO_TARGET_DIR=$out/rust cargo build --release -p loom-bridge -p loom-physics-ffi && CARGO_TARGET_DIR=$out/rust cargo build --release -p loom-runtime --example proof-session) & rust=$!
(cd Devkit/gpui && cargo rustc --release --locked --lib --crate-type cdylib --features capture --message-format=json-render-diagnostics -- -C link-arg=-Wl,-install_name,@rpath/libloom_gpui.dylib | python3 ../desktop/package-library.py libloom_gpui.dylib) > $out/gpui.path & desktop=$!
wait $rust || exit 1; wait $desktop || exit 1
gpui=$(tail -1 $out/gpui.path); echo "GPUI $gpui"
ls $out/rust/release/*.a
export LOOM_RUST_LIBRARY=$out/rust/release LOOM_PHYSICS_LIBRARY=$out/rust/release LOOM_HOST_LIBRARY=$gpui LOOM_PORTABLE=1 LOOM_RUNTIME_PROOF=1 LOOM_PIXEL_PROOF=1
recorder=$(ls $out/swift/release/loom-runtime-record 2>/dev/null)
sed -i '' 's/\.macOS(\.v10_13)/.macOS(.v14)/' Package.swift; head -c 60 Package.swift; echo
([ -f $out/swift/keep-recorder ] && [ -n "$recorder" ] && echo 'RECORDER kept' && exit 0; swift build -c release --scratch-path $out/swift --product loom-runtime-record -Xlinker -L$gpui -Xlinker -lloom_gpui -Xlinker -rpath -Xlinker $gpui 2>&1 | tail -40; test ${PIPESTATUS[0]} = 0 ) & swift=$!
(sed 's/"--offline", //' rust/runtime-proof/native/build.py > rust/runtime-proof/native/build_online.py; CARGO_TARGET_DIR=$gpui/../ python3 -B rust/runtime-proof/native/build_online.py $out/native 2>&1 | tail -20) & adapter=$!
wait $swift || exit 1; wait $adapter
mv $out/rust/manifest.next $out/rust/manifest.json
native=$(ls $gpui/loom-proof-pixels $gpui/../release/loom-proof-pixels $out/native/target/release/loom-proof-pixels 2>/dev/null | head -1); echo "NATIVE $native"
bash ci-pages/compare.sh $out/swift/release/loom-runtime-record $out/rust/release/examples/proof-session "$native"
