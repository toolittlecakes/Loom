set -euo pipefail
export SWIFT_DETERMINISTIC_HASHING=1
K=Sources/LoomCore/Kernel.swift
case $1 in
  base) git checkout -q "$(cat bench-kernel/base)" -- Sources ;;
  patch) ;;
  gather) sed -i 's/^    static func gather(/    @inline(never)\n&/' $K ;;
  record) sed -i 's/^    static func record(/    @inline(never)\n&/' $K ;;
  both) sed -i -E 's/^    static func (record|gather)\(/    @inline(never)\n&/' $K ;;
esac
git diff HEAD --stat | cat
mkdir -p Sources/KernelBench; cp bench-kernel/main.swift Sources/KernelBench/
echo 'package.targets.append(.executableTarget(name: "KernelBench", dependencies: ["LoomCompiler", "LoomCore"]))' >> Package.swift
swift build -c release --product KernelBench 2>&1 | tail -3
b=.build/release/KernelBench
one() { valgrind --tool=callgrind --callgrind-out-file=$2-$3.cg $b $2 $3 2>&1 | awk '/Collected/{print $4}' > $2-$3.n; }
for w in map mapnested place store placenested storenested locals short; do one $1 $w 0 & one $1 $w 100 & wait; echo "INSTR $1 $w $(( ($(cat $w-100.n) - $(cat $w-0.n)) / 100 ))"; done
for n in 0 100; do echo "== map $n"; callgrind_annotate map-$n.cg | grep -E "^ *[0-9,]+ " | head -32 | cut -c1-230; done
