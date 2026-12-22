# Pluto media for Windows x64

Use a new Linux directory with the container specified in .github/workflows/pluto.yml. Check out the Pluto-media commit named in BUILD.txt. In its root run

    bash pluto/configure.sh
    python3 pluto/snapshot.py
    bash pluto/compile.sh

The first command checks the compiler digest and applies pluto/lock.json to the CMake recipes. The second downloads the input graph and verifies the exact commits and archives before the third applies patches and builds libmpv, FFmpeg and ffprobe. Never run the upstream update target here. The source artifact includes one archive per package before patching. The four non-Git archives include the original tarball. The license terms for each package travel with its source. Build recipes and patches stay in the linked GitHub fork of shinchiro/mpv-winbuild-cmake. The complete fork is downloadable from the commit archive linked in BUILD.txt.

The Windows installer uses the media artifacts only after import inspection, playback, export and integration checks. A successful cross compile alone is insufficient. These instructions, the Python helpers and Pluto-specific shell scripts in pluto/ are available under GPL-3.0-or-later. Upstream projects retain their own terms.

The build adds a target-specific Make rule for FFmpeg's vf_gblur.o. It turns off LLVM auto-vectorization for that object only to avoid a Windows crash on unaligned rows, including 270-pixel portrait clips. FFmpeg's own CPU dispatch stays enabled. Verify the Windows executables with 270 by 480 YUV420 and YUV444 blur and a real editor frame export before integrating.
