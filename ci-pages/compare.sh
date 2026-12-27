out=$(dirname $PWD)/out
python3 -B ci-pages/prep.py $1 ../app || exit 1
python3 -B rust/runtime-proof/replay.py --swift $1 --rust $2 2>&1 | tail -3 | cut -c1-700
[ -n "$(ls $out/../Loom/out/proof/all/projection/*/steps.gz out/proof/all/projection/*/steps.gz ../out/proof/all/projection/*/steps.gz 2>/dev/null | head -1)" ] || { echo "NO PROJECTION"; exit 1; }
export LOOM_PROOF_LOCALE_HOST=$1
rm -rf $out/catalog; python3 -B ci-pages/catalog.py $1 $3 $out 2>&1 | grep -E "^(RESULT|TURN|CATALOG failed)" | cut -c1-2500
