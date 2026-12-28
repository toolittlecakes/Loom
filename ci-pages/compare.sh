out=$(dirname $PWD)/out
python3 -B ci-pages/every.py $1 $3
for c in waves $([ -f rust/runtime-proof/check_pixel_strip_glide.py ] && echo strip_glide) $([ -f rust/runtime-proof/check_pixel_search_field.py ] && echo search_field) token_field; do python3 -B rust/runtime-proof/check_pixel_$c.py $1 $3 > check.log 2>&1 && echo "CHECK $c equal" || { echo "CHECK $c DIFFERS"; tail -4 check.log | cut -c1-6000; }; done
python3 -B ci-pages/prep.py $1 ../app $(cat ci-pages/pages) || exit 1
python3 -B rust/runtime-proof/replay.py --swift $1 --rust $2 2>&1 | sed 's/^/REPLAY /' | cut -c1-700
export LOOM_PROOF_LOCALE_HOST=$1
rm -rf $out/catalog; time python3 -B ci-pages/catalog.py $1 $3 $out 2>&1 | cut -c1-6500
