set -euo pipefail
here=$PWD/ci-builtins; out=$PWD/ci-out; c=$out/cases; mkdir -p $out
python3 $here/gen.py $c 3000
([ -s $out/swift/125.swift ] && { cp $out/swift/*.swift $c/; exit 0; }
 python3 rust/numbers/compare.py $out/cmp --cases 10 > $out/cmp.log 2>&1 || { tail -30 $out/cmp.log; exit 1; }
 cd $out/cmp; cp $here/main.swift ref.swift; swiftc -O -swift-version 5 -package-name loom -module-cache-path modules -I . -I $here/../rust/bridge/include ref.swift -module-name Reference -parse-as-library libLoomCore.a libLoomCoreAnimation.a libLoomGame.a libLoomSIMD.a libLoomPortableSIMD.a libLoomWireBytes.a libLoomGeometry.a libLoomBridge.a -L target/release -lloom_bridge -o ref > swift.log 2>&1 || { grep error swift.log; exit 1; }
 for i in $(seq 0 125); do : > $c/$i.swift; echo $i; done | xargs -P4 -I{} bash $here/one.sh {} $c; mkdir -p $out/swift; cp $c/*.swift $out/swift/) &
s=$!
(cat $here/compiler.rs >> rust/compiler/src/vm.rs; cat $here/runtime.rs >> rust/runtime/src/builtins/mod.rs; cd rust; export CASES=$c CARGO_TARGET_DIR=$out/t
 cargo test --release -p loom-compiler --lib ci_builtins 2>&1 | grep -E "^error|test result|^  -->|-->" | head -20 

 git worktree add -q $out/base $(cat $here/base); cat $here/compiler.rs >> $out/base/rust/compiler/src/vm.rs; mkdir -p $out/before; cp $c/*.cases $out/before/
 (cd $out/base/rust; CASES=$out/before CARGO_TARGET_DIR=$out/t2 cargo test --release -p loom-compiler --lib ci_builtins 2>&1 | grep -E "^error|test result" | sed "s/^/BASE /")
 cargo test --release -p loom-runtime --lib ci_builtins 2>&1 | grep -E "^error|test result|-->" | grep -v "ci_page" | head -20) || true
wait $s || exit 1; python3 $here/report.py $c
cp $c/*.swift $out/before/; python3 $here/report.py $out/before | grep "^BUILTIN.*compiler" | sed "s/^BUILTIN/BEFORE/"
for i in 116 122 125; do echo "KINDS $i $(cut -c1 $c/$i.swift | sort | uniq -c | tr '\n' ' ')"; done
