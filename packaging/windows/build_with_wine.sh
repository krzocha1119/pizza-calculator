#!/bin/bash
# Builds installer/PizzaCalculator-Setup-<version>.exe on Linux, using Wine inside a
# Fedora podman container (nothing is installed on the host).
# Usage (from anywhere):  packaging/windows/build_with_wine.sh
# Cache (Wine prefix with Python + Inno Setup, installers): ~/.cache/pizza-calc-wine
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}/pizza-calc-wine"
IMAGE=localhost/pizza-wine-builder
PY_URL=https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe
ISS_URL=https://github.com/jrsoftware/issrc/releases/download/is-6_7_4/innosetup-6.7.4.exe
ISS_SHA256=a549929319f9120716677c685535ca4671e4b937b5fdc87e2585f32d8eb30e8c
VERSION="$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$REPO/__init__.py")"

mkdir -p "$CACHE/downloads" "$CACHE/wineprefix" "$CACHE/out" "$REPO/installer"

if ! podman image exists "$IMAGE"; then
    echo ">> Building Wine container image"
    podman build -t "$IMAGE" -f - "$CACHE" <<'EOF'
FROM registry.fedoraproject.org/fedora:44
RUN dnf -y install --setopt=install_weak_deps=False wine xorg-x11-server-Xvfb xorg-x11-xauth && dnf clean all
ENV WINEDEBUG=-all WINEARCH=win64 WINEPREFIX=/wine XDG_RUNTIME_DIR=/tmp WINEDLLOVERRIDES=mscoree,mshtml=
EOF
fi

cd "$CACHE/downloads"
[ -f python.exe ] || curl -fL -o python.exe "$PY_URL"
[ -f innosetup.exe ] || curl -fL -o innosetup.exe "$ISS_URL"
echo "$ISS_SHA256  innosetup.exe" | sha256sum -c --quiet

run() {
    podman run --rm \
        -v "$CACHE/wineprefix:/wine:Z" -v "$CACHE/downloads:/dl:ro,Z" -v "$CACHE/out:/out:Z" \
        -v "$REPO:/src/pizza_calculator:ro,z" \
        -e XDG_RUNTIME_DIR=/tmp -e WINEDLLOVERRIDES=mscoree,mshtml= \
        "$IMAGE" bash -c "$1"
}

if [ ! -f "$CACHE/wineprefix/drive_c/InnoSetup6/ISCC.exe" ]; then
    echo ">> Setting up Wine prefix (Python + Inno Setup) - one-time, a few minutes"
    run 'xvfb-run -a bash -c "
        wine wineboot -i && wineserver -w
        wine /dl/python.exe /quiet InstallAllUsers=0 TargetDir=C:\\\\Python312 PrependPath=0 Include_test=0 Include_doc=0 Include_tcltk=0 Shortcuts=0 Include_launcher=0
        wine /dl/innosetup.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CURRENTUSER /DIR=C:\\\\InnoSetup6
        wineserver -w" 2>&1 | grep -v MESA || true'
fi

echo ">> Installing build requirements"
run 'wine C:/Python312/python.exe -m pip install -q --disable-pip-version-check --no-warn-script-location -r Z:/src/pizza_calculator/packaging/windows/requirements-build.txt'

echo ">> PyInstaller"
podman unshare rm -rf "$CACHE/out/dist" "$CACHE/out/build"
run 'wine C:/Python312/python.exe -m PyInstaller --noconfirm --clean --log-level WARN --distpath Z:/out/dist --workpath Z:/out/build Z:/src/pizza_calculator/packaging/windows/pizza_calculator.spec'

echo ">> Inno Setup"
run "xvfb-run -a wine C:/InnoSetup6/ISCC.exe /Q /DAppVersion=$VERSION \"/DDistDir=Z:\\\\out\\\\dist\" \"Z:\\\\src\\\\pizza_calculator\\\\packaging\\\\windows\\\\installer.iss\" 2>&1 | grep -v MESA || true"

cp "$CACHE/out/dist/PizzaCalculator-Setup-$VERSION.exe" "$REPO/installer/"
echo ">> Done: $REPO/installer/PizzaCalculator-Setup-$VERSION.exe"
