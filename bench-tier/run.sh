set -euo pipefail
export SWIFT_DETERMINISTIC_HASHING=1
mkdir -p Sources/TierBench; cp bench-tier/main.swift Sources/TierBench/
mkdir -p Sources/KernelBench; cp bench-kernel/main.swift Sources/KernelBench/
echo 'package.targets.append(.executableTarget(name: "TierBench", dependencies: ["LoomCompiler", "LoomCore"]))' >> Package.swift
echo 'package.targets.append(.executableTarget(name: "KernelBench", dependencies: ["LoomCompiler", "LoomCore"]))' >> Package.swift
[ "$1" = base ] && git checkout -q "$(cat bench-tier/base)" -- Sources/LoomCore
swift build -c release --product TierBench -Xswiftc -enable-testing 2>&1 | grep -E "error|Build" | tail -5
swift build -c release --product KernelBench -Xswiftc -enable-testing 2>&1 | grep -E "error|Build" | tail -5
export b=$PWD/.build/release/TierBench v=$1
one() { ir() { valgrind --tool=callgrind --callgrind-out-file=/dev/null $b $1 $2 $3 2>&1 | awk '/Collected/{print $4}'; }
  info=$($b $1 $2 20000); a=$(ir $1 $2 0); c=$(ir $1 $2 500); echo "TREE $2 $1 $v ir $(( (c - a) / 500 )) $info"; }
export -f one
for e in $(seq 0 44); do for t in tree vm kernel; do echo "$t $e"; done; done | xargs -P4 -L1 bash -c 'one $0 $1' | sort -k2n -k3
$b dump > dump.txt; wc -l dump.txt; sha256sum dump.txt
for e in $(seq 0 83); do echo "op $e"; done | xargs -P4 -L1 bash -c 'one $0 $1' | sort -k2n
export k=$PWD/.build/release/KernelBench
kern() { ir() { valgrind --tool=callgrind --callgrind-out-file=/dev/null $k $1 $2 2>&1 | awk '/Collected/{print $4}'; }; a=$(ir $1 0); c=$(ir $1 60); echo "KERNEL $1 $v $(( (c - a) / 60 ))"; }
export -f kern
printf '%s\n' map place store locals short placenested findeq filterlt filterdbl filterbool sortdbl hasdbl hasint hasnone negmod | xargs -P4 -L1 bash -c 'kern $0'
