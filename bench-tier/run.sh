set -euo pipefail
export SWIFT_DETERMINISTIC_HASHING=1
mkdir -p Sources/TierBench; cp bench-tier/main.swift Sources/TierBench/
mkdir -p Sources/KernelBench; cp bench-kernel/main.swift Sources/KernelBench/
echo 'package.targets.append(.executableTarget(name: "TierBench", dependencies: ["LoomCompiler", "LoomCore"]))' >> Package.swift
echo 'package.targets.append(.executableTarget(name: "KernelBench", dependencies: ["LoomCompiler", "LoomCore"]))' >> Package.swift
[ "$1" = base ] || git apply --include="Sources/*" bench-tier/$1.patch
swift build -c release --product TierBench -Xswiftc -enable-testing 2>&1 | grep -E "error|Build" | tail -5
swift build -c release --product KernelBench -Xswiftc -enable-testing 2>&1 | grep -E "error|Build" | tail -5
export b=$PWD/.build/release/TierBench v=$1
export k=$PWD/.build/release/KernelBench; mkdir -p prof
prof() { n=$1; shift; valgrind --tool=callgrind --dump-instr=yes --callgrind-out-file=prof/$n.raw "$@" >/dev/null 2>&1; callgrind_annotate --threshold=100 prof/$n.raw | swift demangle --simplified | cut -c1-400 | head -60 > prof/$n.txt; }
prof ddadd $b op 14 20000 & prof ddlt $b op 22 20000 & prof iiadd $b op 0 20000 & prof idadd $b op 28 20000 & wait
prof bbadd $b op 70 20000 & prof vm29 $b vm 29 5000 & prof filterbool $k filterbool 200 & wait
(objdump -d --no-show-raw-insn $b || llvm-objdump -d --no-show-raw-insn $b) | awk '/^[0-9a-f]+ </{p=($0 ~ /4LoomCore|8LoomCore2VMO|2VMO/ && $0 ~ /VMO/)} p' | swift demangle --simplified | gzip > prof/vm.s.gz
ls -la prof
