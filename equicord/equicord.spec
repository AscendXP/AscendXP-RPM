Name:           equicord
Version:        2.1
Release:        1%{?dist}
Summary:        The other cutest Discord client mod
License:        GPL-3.0-only
URL:            https://equicord.org/
ExclusiveArch:  x86_64

Source0:        equicord.desktop
Source1:        https://discord.com/api/download?platform=linux&format=tar.gz#/discord.tar.gz

BuildRequires:  desktop-file-utils
BuildRequires:  tar

%if 0%{?suse_version}
Requires:       libnotify4
Requires:       mozilla-nss
Requires:       libgtk-3-0
Requires:       xdg-utils
%else
Requires:       libnotify
Requires:       nss
Requires:       gtk3
%endif
Requires:       hicolor-icon-theme
Requires:       coreutils
Requires:       curl
Requires:       tar
Conflicts:      discord

# No compiled binaries bundled by this package.
AutoReqProv:    no
%global debug_package %{nil}

%description
Equicord launcher for the official Discord Linux client. The launcher installs
and updates Discord via its upstream bootstrap, then downloads and applies the
latest Equicord desktop.asar on launch.

%prep
%setup -q -c -T
mkdir -p discord-bin
tar -xzf %{_sourcedir}/discord.tar.gz -C discord-bin --strip-components=1

%build
# Nothing to build.

%install
install -Dm644 %{_sourcedir}/equicord.desktop %{buildroot}%{_datadir}/applications/%{name}.desktop
install -Dm644 discord-bin/discord.png %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/%{name}.png

install -d -m 0755 %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{name} <<'SH'
#!/bin/sh

if [ "$(id -u)" -eq 0 ]; then
    echo "Error: Do not run $0 as root or with sudo!" >&2
    exit 1
fi

CHANNEL=stable
DOWNLOAD=https://updates.discord.com/
EQUICORD_ASAR_URL="https://github.com/Equicord/Equicord/releases/download/latest/desktop.asar"
DISCORD_TARBALL_URL="https://discord.com/api/download?platform=linux&format=tar.gz"
DIR=discord
EXE=Discord
PKG_NAME="equicord"

config_home=${XDG_CONFIG_HOME:-$HOME/.config}
discord_dir="$config_home/$DIR"
discord_host="$discord_dir/$EXE"
equicord_cache="$discord_dir/equicord.asar"
bootstrap="$discord_dir/updater_bootstrap"

fetch() {
    url=$1
    out=$2
    if command -v curl >/dev/null 2>&1; then
        curl -fsSL --connect-timeout 10 --max-time 120 "$url" -o "$out"
    elif command -v wget >/dev/null 2>&1; then
        wget -q -O "$out" "$url"
    else
        echo "Error: curl or wget is required." >&2
        return 127
    fi
}

ensure_bootstrap() {
    [ -x "$bootstrap" ] && return 0

    tmpdir=$(mktemp -d "${TMPDIR:-/tmp}/equicord-bootstrap.XXXXXX") || return 1
    archive="$tmpdir/discord.tar.gz"
    if fetch "$DISCORD_TARBALL_URL" "$archive"; then
        tar -xzf "$archive" -C "$tmpdir" --strip-components=1 || { rm -rf "$tmpdir"; return 1; }
        if [ -f "$tmpdir/updater_bootstrap" ]; then
            cp -f "$tmpdir/updater_bootstrap" "$bootstrap" || { rm -rf "$tmpdir"; return 1; }
            chmod 755 "$bootstrap"
            rm -rf "$tmpdir"
            return 0
        fi
    fi
    rm -rf "$tmpdir"
    return 1
}

update_equicord_asar() {
    mkdir -p "$discord_dir" || return 1
    tmp="${equicord_cache}.tmp.$$"
    if fetch "$EQUICORD_ASAR_URL" "$tmp"; then
        if [ -s "$tmp" ]; then
            mv -f "$tmp" "$equicord_cache"
            return 0
        fi
    fi
    rm -f "$tmp"
    return 1
}

if [ ! -x "$discord_host" ]; then
    mkdir -p "$discord_dir" || exit 1

    ensure_bootstrap || { echo "Error: failed to obtain Discord updater bootstrap." >&2; exit 1; }

    app_dir=$("$bootstrap" "$discord_dir" "$CHANNEL" 2>/dev/null) \
        || app_dir=$("$bootstrap" --no-zenity "$discord_dir" "$CHANNEL" 2>/dev/null) \
        || app_dir=$("$bootstrap" "$discord_dir" "$CHANNEL" "$DOWNLOAD" 2>/dev/null) \
        || app_dir=$("$bootstrap" "$discord_dir" "$CHANNEL") || exit 2
    app_dir=$(printf '%s\n' "$app_dir" | tail -n 1)
    [ -n "$app_dir" ] || { echo "Error: Discord bootstrap returned no app directory." >&2; exit 2; }
    ln -fs "$discord_dir/$app_dir/$EXE" "$discord_host"
    exec "$0" "$@"
fi

DISCORD_ROOT="$(dirname "$(readlink -f "$discord_host")")"
RESOURCES="$DISCORD_ROOT/resources"
mkdir -p "$RESOURCES" || exit 1

# Update Equicord mod (latest upstream), fall back to cached copy.
update_equicord_asar || true

[ -s "$equicord_cache" ] || { echo "Error: Equicord desktop.asar is not available. Check your internet connection." >&2; exit 1; }
cp -f "$equicord_cache" "$RESOURCES/equicord.asar" || exit 1

# Install loader as an unpacked app directory (no asar tool needed).
if [ -f "$RESOURCES/app.asar" ] && [ ! -e "$RESOURCES/_app.asar" ]; then
    mv -f "$RESOURCES/app.asar" "$RESOURCES/_app.asar" || exit 1
fi

mkdir -p "$RESOURCES/app" || exit 1
cat > "$RESOURCES/app/package.json" <<'EOF'
{"name":"discord","main":"index.js"}
EOF
cat > "$RESOURCES/app/index.js" <<'EOF'
require(require("path").resolve(require("electron").app.getAppPath(), "..", "equicord.asar"));
EOF

exec "$discord_host" "$@"
SH
chmod 0755 %{buildroot}%{_bindir}/%{name}

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{name}.desktop || :

%files
%{_bindir}/%{name}
%{_datadir}/applications/%{name}.desktop
%dir %{_datadir}/icons/hicolor
%dir %{_datadir}/icons/hicolor/256x256
%dir %{_datadir}/icons/hicolor/256x256/apps
%{_datadir}/icons/hicolor/256x256/apps/%{name}.png

%changelog
* Sat Dec 20 2025 AscendXP <maintainer@example.com> - 1-1
- Redo packaging as a launcher-only Equicord package
- Install/update Discord via official bootstrap on first launch
- Download and apply latest Equicord desktop.asar on launch
- Add desktop entry and official Discord icon
