set -euo pipefail
mode=$1
here=$PWD/ci-answers; out=$PWD/ci-out; mkdir -p $out
git worktree add -q $out/patch HEAD~1; git worktree add -q $out/base HEAD~2
[ $mode = answers ] && { swift --version; (python3 $out/patch/rust/numbers/compare.py $out/cmp > $out/cmp.log 2>&1 || true) & }
exprs() { case $1 in int) echo "7 3";; double) echo "7.5 1.5";; mixed) echo "7 1.5";; esac; }
for v in base patch; do
  r=$out/$v/rust
  cat $here/compiler.rs >> $r/compiler/src/vm.rs; neg='Ok(loom_numbers::negated(crate::values::Values { constants: \&constants, arena: \&arena }.number(a)).into())'; [ $v = base ] && neg='Ok(Value::Null)'
  sed "s/NEGATION/$neg/" $here/runtime.rs >> $r/runtime/src/builtins/mod.rs; cp $here/page.rs $r/runtime/examples/ci_page.rs
  ([ $mode = answers ] || (cd $r && cargo build --release -q -p loom-compiler --bin loom-compile && cargo build --release -q -p loom-runtime --example ci_page)
   cd $r
   for c in compiler runtime; do [ $mode$c = speedruntime ] || cargo test --release --no-run -p loom-$c --lib 2>&1 | tee /dev/stderr | sed -n 's/.*Executable.*(\(.*\))/\1/p' > $out/$v-$c.path; done) &
done; wait
if [ $mode = answers ]; then
cat $out/cmp.log | tail -30
for v in base patch; do for c in compiler runtime; do (cd $out/$v/rust/; CASES=$out/cmp/cases OUT=$out/cmp/$v-$c ./$(cat $out/$v-$c.path) ci_answers::answers | tail -2) & done; done; wait
python3 $here/compare_all.py $out/cmp
mkdir -p $out/texts; python3 $here/texts.py $out/texts/cases
sed -e 's/        case 2: return .int/        case 4: return .string(["", "2", "-3", "2.5", "9007199254740993", "nan", "inf", "x"][Int(bits)])\n        case 5: return .list([.int(1)])\n&/' -e 's/        default: fatalError.*/        case let .string(s): (4, s.utf8.reduce(UInt64(7)) { $0 \&* 31 \&+ UInt64($1) })\n        case let .list(l): (5, UInt64(l.count))\n&/' $out/patch/rust/numbers/compare.swift > $out/texts/main.swift
(cd $out/cmp; swiftc -O -swift-version 5 -package-name loom -module-cache-path modules -I . -I $out/patch/rust/bridge/include $out/texts/main.swift -module-name Reference -parse-as-library libLoomCore.a libLoomCoreAnimation.a libLoomGame.a libLoomSIMD.a libLoomPortableSIMD.a libLoomWireBytes.a libLoomGeometry.a libLoomBridge.a -L target/release -lloom_bridge -o texts-swift && ./texts-swift $out/texts/cases $out/texts/swift)
for v in base patch; do for c in compiler runtime; do (cd $out/$v/rust/; CASES=$out/texts/cases OUT=$out/texts/$v-$c ./$(cat $out/$v-$c.path) ci_answers::answers | tail -2); done; done
python3 $here/compare_all.py $out/texts
exit 0; fi
ir() { valgrind --tool=callgrind --callgrind-out-file=/dev/null "$@" 2>&1 | awk '/Collected/{print $4}'; }
export -f ir; export out
mkdir -p $out/src; for k in int double mixed; do set -- $(exprs $k)
  P="state a = $1
state b = $2
"
  printf '%sVStack {\n' "$P" > $out/src/$k-arith.loom; for op in + - '*' / %; do echo "Text(\"x\").opacity(((((a $op b) $op b) $op b) $op b) $op b)"; done >> $out/src/$k-arith.loom; echo "Button(\"b\") { a = b; b = a } }" >> $out/src/$k-arith.loom
  printf '%sVStack {\n' "$P" > $out/src/$k-cmp.loom; for op in == != '<' '<=' '>' '>='; do echo "Text(\"x\").opacity(a $op b ? 1 : 0)"; done >> $out/src/$k-cmp.loom; echo "Button(\"b\") { a = b; b = a } }" >> $out/src/$k-cmp.loom
  printf '%sVStack {\n' "$P" > $out/src/$k-fn.loom; for f in "-a" "abs(a)" "floor(a)" "round(b)" "ceil(b)" "pow(a, b)" "sqrt(a)"; do echo "Text(\"x\").opacity($f)"; done >> $out/src/$k-fn.loom; echo "Button(\"b\") { a = b; b = a } }" >> $out/src/$k-fn.loom
done
for k in ints doubles mixed; do
  L=$(python3 -c "import random; r=random.Random(5); k='$k'; print(', '.join(str(r.randrange(1000)) if k=='ints' or (k=='mixed' and i%2) else str(r.randrange(1000)+0.5) for i in range(100)))")
  printf 'state a = [%s]\nstate b = 3\nstate c = 7.5\nVStack {\nText("x").opacity(sort(a).count)\nText("x").opacity(min(b, c) + max(b, c))\nText("x").opacity(min(b, 5) + max(b, 9))\nText("x").opacity(clamp(b, 4, 9) + clamp(c, 1.5, 6.5))\nButton("b") { a = [1]; b = 4; c = 2.5 }\n}\n' "$L" > $out/src/z-sort-$k.loom; done
ls $out/src/*.loom > $out/pages; for v in base patch; do $out/$v/rust/target/release/loom-compile $out/pages-$v - - < $out/pages; done; ls $out/pages-patch; diff -r $out/pages-base $out/pages-patch && echo same bytecode
page() { p=$out/$1/rust/target/release/examples/ci_page; f=$(ls $out/pages-$1/$2.*b* | head -1); $p $f 0; a=$(ir $p $f 0); c=$(ir $p $f 1000); echo "PAGE $(basename $(sed -n $(($2+1))p $out/pages)) $1 $(( (c-a)/1000 ))"; }
comp() { p=$out/$1/rust/$(cat $out/$1-compiler.path); export SPEED=$2; a=$(ROUNDS=1 ir $p ci_answers::speed); c=$(ROUNDS=2001 ir $p ci_answers::speed); echo "COMPILER $2 $1 $(( (c-a)/2000 ))"; }
export -f page comp
(for v in base patch; do for n in $(seq 0 11); do echo page $v $n; done; for k in isort dsort mfew iarith darith marith icmp dcmp mcmp scmp ineg dneg ifloor dfloor iabs dabs ipow dpow ilong dlong mlong ifn dfn mfn; do echo comp $v $k; done; done) | xargs -P4 -L1 bash -c '$0 $1 $2' | sort -k1,2

