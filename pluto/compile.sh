#!/usr/bin/env bash
set -euo pipefail
export PATH="$PWD/cross/bin:$PATH"
ninja -C out -j 3 -k 1 mpv
mkdir -p media
cp cross/x86_64-w64-mingw32/bin/ff{mpeg,probe}.exe out/packages/mpv-dev/libmpv-2.dll media/
cp -r out/packages/mpv-dev/include media/
for f in media/*.exe media/*.dll; do
  x86_64-w64-mingw32-strip -s "$f"
  x86_64-w64-mingw32-objdump -p "$f" | grep 'DLL Name' | tee -a media/imports.txt
done
# Reject mandatory GPU driver loaders or extra cross-compiler runtimes.
if grep -Eiq 'DLL Name: (vulkan-1|libc\+\+|libunwind|libwinpthread-1|libgcc_s_seh-1|libstdc\+\+-6)\.dll' media/imports.txt; then
  echo "Unexpected runtime dependency" >&2
  exit 1
fi
cp inputs.json media/
(cd media && sha256sum *.exe *.dll > SHA256SUMS)
