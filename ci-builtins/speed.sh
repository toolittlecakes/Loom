set -euo pipefail
here=$PWD/ci-builtins; out=$PWD/ci-out; mkdir -p $out
git worktree add -q $out/patch HEAD~1; git worktree add -q $out/base $(cat $here/base)
for v in base patch; do (cat $here/compiler.rs >> $out/$v/rust/compiler/src/vm.rs; cat $here/runtime.rs >> $out/$v/rust/runtime/src/builtins/mod.rs; cd $out/$v/rust
  cargo build --release -q -p loom-compiler --bin loom-compile; cargo test --release --no-run -p loom-compiler --lib 2>&1 | tee /dev/stderr | sed -n 's/.*Executable.*(\(.*\))/\1/p' > $out/$v.path; cargo test --release --no-run -p loom-runtime --lib 2>&1 | tee /dev/stderr | sed -n 's/.*Executable.*(\(.*\))/\1/p' > $out/$v.rpath) & done; wait
ir() { valgrind --tool=callgrind --callgrind-out-file=/dev/null "$@" 2>&1 | awk '/Collected/{print $4}'; }
one() { p=$out/$1/rust/$(cat $out/$1.path); export SPEED=$2; a=$(ROUNDS=1 ir $p ci_builtins::speed); b=$(ROUNDS=201 ir $p ci_builtins::speed); echo "SPEED $2 $1 $(( (b-a)/200 ))"; }
rone() { p=$out/$1/rust/$(cat $out/$1.rpath); export RSPEED=$2; a=$(ROUNDS=1 ir $p ci_builtins::speed); b=$(ROUNDS=101 ir $p ci_builtins::speed); echo "SPEED rt-$2 $1 $(( (b-a)/100 ))"; }
export -f ir one rone; export out
(cd rust/compiler/tests/fixtures/pages; find $PWD -name '*.loom') | sort > $out/pages
for v in base patch; do $out/$v/rust/target/release/loom-compile $out/pages-$v - - < $out/pages > $out/$v.log 2>&1 || tail -3 $out/$v.log; done
ls $out/pages-patch | wc -l; diff -rq $out/pages-base $out/pages-patch && echo "SPEED same bytecode of $(wc -l < $out/pages) pages"
for v in base patch; do echo "SPEED pages $v $(ir $out/$v/rust/target/release/loom-compile $out/w-$v - - < $out/pages)"; done
(for v in base patch; do for k in sort-ints sort-doubles sort-ascii sort-texts sort-records sortBy-ints sortBy-ascii groupBy-ascii few-ints few-ascii few-texts unique-ints unique-ascii unique-texts unique-records contains-ints contains-ascii contains-texts filter-records capitalize-ascii capitalize-texts has-ascii has-texts has-lines columns-ascii columns-texts columns-emoji clusters-texts clusters-emoji miss-ascii miss-texts count-ascii count-texts make-ascii make-texts; do echo $v $k; done; done) | xargs -P4 -L1 bash -c 'one $0 $1' | sort -k2,3
(for v in base patch; do echo $v json-small; echo $v json-mixed; for f in count has miss indexOf reverse trim substring capitalize percent; do for k in ascii russian lines thai emoji marks hindi; do echo $v $f-$k; done; done; done) | xargs -P4 -L1 bash -c 'rone $0 $1' | sort -k2,3
