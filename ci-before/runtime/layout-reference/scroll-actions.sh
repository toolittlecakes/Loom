#!/bin/sh
cd "$(dirname "$0")" || exit 1
sed -e '/^import CLoomHost/d' -e 's/^import LoomCore$/@testable import LoomCore/' -e 's/private var requests/var requests/' \
    ../../../Sources/LoomUI/Renderer/ScrollActions.swift > Sources/ScrollReference/ScrollActions.swift
