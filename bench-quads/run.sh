set -euo pipefail
F="-swift-version 5 -package-name loom -O -wmo -parse-as-library"
P=Sources/LoomCore/ShaderProgram
mk(){ mkdir -p out/$1
swiftc $F -emit-module -emit-module-path out/$1/LoomCore.swiftmodule -module-name LoomCore -c -o out/$1/core.o $2 bench-quads/spec.swift $(ls $P/*.swift | grep -vE "Placed|Coding")
swiftc $F -I out/$1 -emit-module -emit-module-path out/$1/LoomCompiler.swiftmodule -module-name LoomCompiler -c -o out/$1/comp.o Sources/LoomCompiler/ShaderLanguage/*.swift
swiftc $F -I out/$1 -module-name Bench -o out/$1/bench bench-quads/bench.swift bench-quads/stub.swift $3 $4 out/$1/core.o out/$1/comp.o; }
mk base bench-quads/PlacedBase.swift bench-quads/RasterBase.swift bench-quads/qb.swift
mk patch $P/ShaderProgramPlaced.swift bench-quads/RasterPatch.swift bench-quads/qp.swift
for i in $(seq 1 12); do for v in base patch; do out/$v/bench | sed "s/^/$v /"; done; done | sort -k1,2 -k3n | awk '{k=$1" "$2; n[k]++; if(n[k]==1) a[k]=$3; if(n[k]==6) b[k]=$3; h[k]=$5} END{for(k in a) print "TIME",k,"min",a[k],"median",b[k],h[k]}'
for w in atlas shader placed; do for v in base patch; do echo "INSTR $w $v $(valgrind --tool=none true 2>/dev/null; valgrind --tool=callgrind --callgrind-out-file=/dev/null out/$v/bench $w 2>&1 | grep -E 'Collected|refs' | head -1)"; done; done
