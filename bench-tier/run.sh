set -euo pipefail
export SWIFT_DETERMINISTIC_HASHING=1
mkdir -p Sources/TierBench; cp bench-tier/main.swift Sources/TierBench/
echo 'package.targets.append(.executableTarget(name: "TierBench", dependencies: ["LoomCompiler", "LoomCore"]))' >> Package.swift
swift build -c release --product TierBench -Xswiftc -enable-testing 2>&1 | grep -E "error|Compiling|Build" | tail -5
export b=$PWD/.build/release/TierBench
one() { ir() { valgrind --tool=callgrind --callgrind-out-file=/dev/null $b $1 $2 $3 2>&1 | awk '/Collected/{print $4}'; }
  info=$($b $1 $2 20000); a=$(ir $1 $2 0); c=$(ir $1 $2 500); echo "TIER $2 $1 ir $(( (c - a) / 500 )) $info"; }
export -f one
for e in $(seq 0 36); do for t in tree kernel vm; do echo "$t $e"; done; done | xargs -P4 -L1 bash -c 'one $0 $1' | sort -k2n -k3
