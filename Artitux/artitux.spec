%if 0%{?fedora}
%global buildforkernels akmod
%global debug_package %{nil}
%endif

Name:           artitux
Version:        0.1.6.1
Release:        1%{?dist}
Summary:        Artitux launcher with kernel module support

License:        AGPL-3.0-or-later
URL:            https://github.com/Lumice/artitux
Source0:        artitux
Source1:        README.md
Source2:        LICENSE
Source3:        %{url}/archive/refs/heads/main.zip

BuildRequires:  bash
BuildRequires:  kmodtool
BuildRequires:  unzip
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  elfutils-libelf-devel
BuildRequires:  systemd-rpm-macros

Requires:       bash
Requires:       coreutils
Requires:       curl
Requires:       grep
Requires:       sed
Requires:       util-linux-core

ExclusiveArch:  x86_64

%{expand:%(kmodtool --target %{_target_cpu} --repo fedora --kmodname %{name}-kmod %{?buildforkernels:--%{buildforkernels}} %{?kernels:--for-kernels "%{?kernels}"} 2>/dev/null)}

%description
Installs a single /usr/bin/artitux script. On game launches it resolves the
selected Artitux GitHub release, verifies the release manifest and ELF marker,
and publishes a user-local Artitux.so when missing or newer. It then runs the
game with the upstream Artitux launcher behavior, including --check, --version,
--sysroot, LD_PRELOAD handling, sysroot management, and game launching. A
polkit-gated cpuid-fault-emulation.service and artitux.service are managed with
multi-process client tracking when their rules are installed; --check reports
and starts them too.

This RPM does not contain Artitux.so; the launcher downloads it from
https://github.com/Lumice/artitux. Review redistribution terms before
submitting to official Fedora repositories.

%package kmod
Summary:        Per-process XCR0 and UMIP kernel module
Requires:       akmods

%description kmod
Out-of-tree kernel module providing per-process XCR0=0x7 control and
UMIP-compatible SGDT/SIDT handling.

%package kmod-common
Summary:        Common files for the Artitux kernel module
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}
Requires:       %{name}-kmod = %{version}-%{release}
Requires:       polkit
Requires:       systemd

%description kmod-common
Systemd service and Polkit rule for loading and managing the Artitux kernel
module.

%package full
Summary:        Metapackage for the complete Artitux runtime
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}
Requires:       %{name}-kmod-common = %{version}-%{release}

%description full
Installs the Artitux launcher, kernel module, and systemd/polkit integration.

%prep
%setup -q -c -T
unzip -q %{SOURCE3}

for kernel_version in %{?kernel_versions}; do
    kver="${kernel_version%%___*}"
    mkdir -p "_kmod_build_${kver}"
    cp -a artitux-main/kmod/. "_kmod_build_${kver}/"
done

%build
for kernel_version in %{?kernel_versions}; do
    kver="${kernel_version%%___*}"
    kdir="${kernel_version##*___}"
    make -C "_kmod_build_${kver}" KREL="${kver}" KDIR="${kdir}" %{?_smp_mflags} all
done

%install
# Launcher and documentation.
install -Dpm 0755 %{SOURCE0} %{buildroot}%{_bindir}/artitux
install -Dpm 0644 %{SOURCE1} %{buildroot}%{_pkgdocdir}/README.md
install -Dpm 0644 %{SOURCE2} %{buildroot}%{_pkgdocdir}/LICENSE

# Kernel module.
for kernel_version in %{?kernel_versions}; do
    kver="${kernel_version%%___*}"
    install -Dpm0644 "_kmod_build_${kver}/artitux_kmod.ko" \
        "%{buildroot}%{kmodinstdir_prefix}/${kver}/%{kmodinstdir_postfix}/artitux_kmod.ko"
done

%{?akmod_install}

# Service and Polkit rule used by the launcher.
install -d -m 0755 %{buildroot}%{_unitdir}
cat > %{buildroot}%{_unitdir}/artitux.service <<'EOF'
[Unit]
Description=Artitux Kernel Module
After=systemd-modules-load.service
Before=display-manager.service

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStartPre=-/bin/sh -c '/usr/bin/systemctl stop artitux-kmod-unload.timer artitux-kmod-unload.service >/dev/null 2>&1 || true'
ExecStart=/usr/sbin/modprobe artitux_kmod
ExecStop=-/usr/bin/systemd-run --quiet --collect --unit=artitux-kmod-unload --on-active=5s /bin/sh -c '/usr/bin/systemctl is-active --quiet artitux.service && exit 0; /usr/sbin/modprobe -r artitux_kmod'

[Install]
WantedBy=multi-user.target
EOF

install -d -m 0755 %{buildroot}%{_datadir}/polkit-1/rules.d
cat > %{buildroot}%{_datadir}/polkit-1/rules.d/10-artitux.rules <<'EOF'
polkit.addRule(function(action, subject) {
    if (action.id == "org.freedesktop.systemd1.manage-units" &&
        action.lookup("unit") == "artitux.service") {
        var verb = action.lookup("verb");
        if (verb == "start" || verb == "stop" || verb == "restart") {
            if (subject.isInGroup("wheel")) {
                return polkit.Result.YES;
            }
        }
    }
});
EOF

%check
bash -n %{SOURCE0}

%post kmod-common
%systemd_post artitux.service

%preun kmod-common
%systemd_preun artitux.service

%postun kmod-common
%systemd_postun_with_restart artitux.service

%files
%{_bindir}/artitux
%license %{_pkgdocdir}/LICENSE
%doc %{_pkgdocdir}/README.md

%files kmod
%{?akmod_files}

%files kmod-common
%{_unitdir}/artitux.service
%{_datadir}/polkit-1/rules.d/10-artitux.rules

%files full
# Metapackage: no files.

%changelog
* Mon Dec 21 2026 Lumice <maintainer@example.com> - 1.0.0-1
- Merge launcher and akmod kernel module into one artitux-full.spec
- Add artitux-full metapackage
- Coordinate cpuid-fault-emulation.service and artitux.service with launcher
- Use upstream AGPL-3.0-or-later license text

* Sat Nov 21 2026 Lumice <maintainer@example.com> - 0.1.6-1
- Initial Fedora akmod packaging
- Add systemd service
- Add Polkit rule
