op=$1; c=$2
perl -e 'alarm 240; exec @ARGV' ./ref $op $c/$op.cases $c/$op.swift 2> $c/$op.err || echo "SWIFT $op failed: $(grep -m6 -iE 'fatal|crash| in ' $c/$op.err | head -c 600 | tr '\n' ' ')"
