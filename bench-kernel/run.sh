set -euo pipefail
export SWIFT_DETERMINISTIC_HASHING=1
root=$PWD
git worktree add -f ../base "$(cat bench-kernel/base)"
for d in "$root" "$root/../base"; do
  mkdir -p "$d/Sources/KernelBench"; cp bench-kernel/main.swift "$d/Sources/KernelBench/"
  sed -i '0,/^    targets: \[/s//    targets: [\n        .executableTarget(name: "KernelBench", dependencies: ["LoomCompiler", "LoomCore"]),/' "$d/Package.swift"
  (cd "$d" && swift build -c release --product KernelBench 2>&1 | tail -5)
done
declare -A bin=([patch]="$root/.build/release/KernelBench" [base]="$root/../base/.build/release/KernelBench")
names="map mapnested place store placenested storenested locals"
for i in $(seq 1 15); do for w in $names; do for v in base patch; do echo "$v $("${bin[$v]}" $w 1500)"; done; done; done | sort -k2,2 -k1,1 -k3,3g | awk '{k=$2" "$1; n[k]++; if(n[k]==1)a[k]=$3; if(n[k]==8)b[k]=$3} END{for(k in a) print "TIME",k,"min",a[k],"median",b[k]}' | sort
ir() { valgrind --tool=callgrind --callgrind-out-file=/dev/null "$1" "$2" "$3" 2>&1 | awk '/Collected/{print $4}'; }
for w in $names; do for v in base patch; do
  a=$(ir "${bin[$v]}" $w 0); b=$(ir "${bin[$v]}" $w 100); echo "INSTR $w $v per-call $(( (b - a) / 100 ))"
done; done
