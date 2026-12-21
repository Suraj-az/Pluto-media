#!/usr/bin/env bash
set -euo pipefail
git config --global --add safe.directory "$PWD"
git config --global user.name "Media build"
git config --global user.email "41898282+github-actions[bot]@users.noreply.github.com"
git config --global http.version HTTP/1.1
curl --fail -LsS --retry 4 -o compiler.tar.xz https://github.com/mstorsjo/llvm-mingw/releases/download/20261215/llvm-mingw-20261215-ucrt-ubuntu-22.04-x86_64.tar.xz
echo '7f4e94c4c3a22644d55d161c15c3c0cb4aae2373a83af87e460bb8c0af7058be  compiler.tar.xz' | sha256sum -c -
mkdir -p cross
tar -xJf compiler.tar.xz --strip-components=1 -C cross
for a in pkg-config pkgconf; do ln -sf "$(command -v pkgconf)" "cross/bin/x86_64-w64-mingw32-$a"; done
for a in gcc g++ clang clang++; do
  f="cross/bin/x86_64-w64-mingw32-$a"
  test -e "$f"
  case "$a" in *++) driver=clang++ ;; *) driver=clang ;; esac
  # Keep the native llvm-mingw wrappers intact under their original names.
  if [[ "$a" == gcc || "$a" == g++ ]]; then
    unlink "$f"
    printf '#!/bin/bash\nexec "%s/bin/x86_64-w64-mingw32-%s" -static -Wno-unused-command-line-argument "$@"\n' "$PWD/cross" "$driver" > "$f"
    chmod +x "$f"
  fi
done
export PATH="$PWD/cross/bin:$PATH"
x86_64-w64-mingw32-gcc --version
python3 pluto/pin.py
cmake -S . -B out -G Ninja -DCOMPILER_TOOLCHAIN=clang -DTARGET_ARCH=x86_64-w64-mingw32 -DGCC_ARCH=x86-64 \
  -DCMAKE_INSTALL_PREFIX="$PWD/cross" -DMINGW_INSTALL_PREFIX="$PWD/cross/x86_64-w64-mingw32" \
  -DSINGLE_SOURCE_LOCATION="$PWD/src_packages" -DENABLE_CCACHE=OFF -DCLANG_PACKAGES_LTO=OFF
