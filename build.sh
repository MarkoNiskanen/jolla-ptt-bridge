#!/bin/sh
set -eu
cd "$(dirname "$0")"
TOP="$PWD/rpmbuild"
mkdir -p "$TOP/SOURCES" "$TOP/SPECS"
cp ptt-bridge-v04.py jolla-ptt.service jolla-ptt.conf README-fi.md README-en.md LICENSE "$TOP/SOURCES/"
cp jolla-ptt-bridge.spec "$TOP/SPECS/"
rpmbuild --define "_topdir $TOP" -bb "$TOP/SPECS/jolla-ptt-bridge.spec"
