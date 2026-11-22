%if 0%{?fedora}
%global buildforkernels akmod
%global debug_package %{nil}
%endif

Name:           cpuid-fault-emulation-kmod
Version:        1.0.1
Release:        1%{?dist}
Summary:        Linux CPUID fault emulation kernel module
License:        GPL-2.0-only
URL:            https://github.com/AscendXP/cpuid-fault-emulation-kmod
Source0:        cpuid_fault_emulation.zip

BuildRequires:  kmodtool
BuildRequires:  unzip
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  elfutils-libelf-devel
BuildRequires:  systemd-rpm-macros
Requires:       akmods
ExclusiveArch:  x86_64

%{expand:%(kmodtool --target %{_target_cpu} --repo fedora --kmodname %{name} %{?buildforkernels:--%{buildforkernels}} %{?kernels:--for-kernels "%{?kernels}"} 2>/dev/null)}

%description
Out-of-tree kernel module that provides CPUID fault emulation support on CPUs
without native CPUID faulting.

%package common
Summary:        Common files for CPUID fault emulation kernel module
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}

%description common
Systemd service and Polkit rule for loading and managing the CPUID fault
emulation kernel module.

%prep
%setup -q -c -T
unzip -q %{SOURCE0}

for kernel_version in %{?kernel_versions}; do
    kver="${kernel_version%%___*}"
    mkdir -p "_kmod_build_${kver}"
    find . -mindepth 1 -maxdepth 1 ! -name '_kmod_build_*' -exec cp -a {} "_kmod_build_${kver}/" \;
done

%build
for kernel_version in %{?kernel_versions}; do
    kver="${kernel_version%%___*}"
    kdir="${kernel_version##*___}"
    make -C "${kdir}" M="${PWD}/_kmod_build_${kver}" KERNEL="${kver}" %{?_smp_mflags} modules
done

%install
for kernel_version in %{?kernel_versions}; do
    kver="${kernel_version%%___*}"
    install -Dpm0644 "_kmod_build_${kver}/cpuid_fault_emulation.ko" \
        "%{buildroot}%{kmodinstdir_prefix}/${kver}/%{kmodinstdir_postfix}/cpuid_fault_emulation.ko"
done

%{?akmod_install}

install -d -m 0755 %{buildroot}%{_unitdir}
cat > %{buildroot}%{_unitdir}/cpuid-fault-emulation.service <<'EOF'
[Unit]
Description=CPUID Fault Emulation
Before=display-manager.service libvirtd.service virtqemud.service
After=basic.target

[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/bin/sh -c 'modprobe -r kvm_amd 2>/dev/null || true; modprobe -r kvm 2>/dev/null || true; modprobe cpuid_fault_emulation 2>/dev/null || true'
ExecStop=/bin/sh -c 'modprobe -r cpuid_fault_emulation 2>/dev/null || true; modprobe kvm_amd 2>/dev/null || true'

[Install]
WantedBy=multi-user.target
EOF

install -d -m 0755 %{buildroot}%{_datadir}/polkit-1/rules.d
cat > %{buildroot}%{_datadir}/polkit-1/rules.d/10-cpuid-fault-emulation.rules <<'EOF'
polkit.addRule(function(action, subject) {
    if (action.id == "org.freedesktop.systemd1.manage-units" &&
        action.lookup("unit") == "cpuid-fault-emulation.service") {
        var verb = action.lookup("verb");
        if (verb == "start" || verb == "stop" || verb == "restart") {
            if (subject.isInGroup("wheel")) {
                return polkit.Result.YES;
            }
        }
    }
});
EOF

%post common
%systemd_post cpuid-fault-emulation.service

%preun common
%systemd_preun cpuid-fault-emulation.service

%postun common
%systemd_postun_with_restart cpuid-fault-emulation.service

%posttrans common
if grep -qw umip /proc/cpuinfo; then
    echo -e "\033[1;31mREMINDER:\033[0m Your CPU supports UMIP. Add \033[1mclearcpuid=umip\033[0m to your kernel parameters and reboot."
fi

if grep -qw cpuid_fault /proc/cpuinfo; then
    echo "Native CPUID faulting detected; package is unnecessary."
else
    echo "Native CPUID faulting not detected; enabling CPUID fault emulation service."
    if [ "$1" -eq 1 ] && [ -x /usr/bin/systemctl ]; then
        /usr/bin/systemctl enable --now cpuid-fault-emulation.service || :
    fi
    echo -e "\033[31mREMINDER:\033[0m For Secure Boot, ensure your akmods MOK key is enrolled via mokutil."
fi

%files common
%{_unitdir}/cpuid-fault-emulation.service
%{_datadir}/polkit-1/rules.d/10-cpuid-fault-emulation.rules

%changelog
* Sat Nov 21 2026 AscendXP <maintainer@example.com> - 1.0.1-1
- Initial Fedora akmod packaging
- Add systemd service and Polkit rule
