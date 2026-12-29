%if 0%{?fedora}
%global buildforkernels akmod
%global debug_package %{nil}
%endif

Name:           aic8800d80-legacy-mcu1-kmod
Version:        1.0.5.1
Release:        2%{?dist}
Summary:        AIC8800D80 USB Wi-Fi and Bluetooth kernel modules (legacy MCU1)
License:        GPL-2.0-only
URL:            https://github.com/shenmintao/aic8800d80
Source0:        %{url}/archive/refs/heads/legacy-mcu1.zip

BuildRequires:  kmodtool
BuildRequires:  unzip
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  elfutils-libelf-devel
BuildRequires:  python3
Requires:       akmods
Conflicts:      aic8800d80-kmod

%{expand:%(kmodtool --target %{_target_cpu} --repo fedora --kmodname %{name} %{?buildforkernels:--%{buildforkernels}} %{?kernels:--for-kernels "%{?kernels}"} 2>/dev/null)}

%description
Out-of-tree AIC8800 USB driver for legacy MCU1 hardware revisions.
Includes Wi-Fi support, Bluetooth firmware loading, USB ZLP quirk support,
udev mode-switch rules, and firmware for MCU1 devices.

%package common
Summary:        Firmware and configuration for AIC8800D80 (legacy MCU1)
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}
Requires:       usb_modeswitch

%description common
Firmware, udev rules, and USB modeswitch configuration for legacy MCU1
AIC8800D80 adapters.

%prep
%setup -q -c -T
unzip -q %{SOURCE0}

for kernel_version in %{?kernel_versions}; do
    kver="${kernel_version%%___*}"
    mkdir -p "_kmod_build_${kver}"
    cp -a aic8800d80-legacy-mcu1/drivers/aic8800/. "_kmod_build_${kver}/"
done

%build
for kernel_version in %{?kernel_versions}; do
    kver="${kernel_version%%___*}"
    kdir="${kernel_version##*___}"
    %make_build -C "_kmod_build_${kver}" KVER="${kver}" KDIR="${kdir}"
done

%install
for kernel_version in %{?kernel_versions}; do
    kver="${kernel_version%%___*}"
    install_dir="%{buildroot}%{kmodinstdir_prefix}${kver}%{kmodinstdir_postfix}"
    install -Dpm0644 "_kmod_build_${kver}/aic8800_fdrv/aic8800_fdrv.ko" "${install_dir}/aic8800_fdrv.ko"
    install -Dpm0644 "_kmod_build_${kver}/aic_load_fw/aic_load_fw.ko" "${install_dir}/aic_load_fw.ko"
    install -Dpm0644 "_kmod_build_${kver}/aic_zlp_quirk/aic_zlp_quirk.ko" "${install_dir}/aic_zlp_quirk.ko"
done

%{?akmod_install}

install -Dpm0644 aic8800d80-legacy-mcu1/aic.rules %{buildroot}/usr/lib/udev/rules.d/90-aic8800-mode-switch.rules
install -Dpm0644 aic8800d80-legacy-mcu1/usb_modeswitch/1111_1111 %{buildroot}/etc/usb_modeswitch.d/1111:1111
install -d -m 0755 %{buildroot}/usr/lib/firmware
cp -a aic8800d80-legacy-mcu1/fw/aic8800* %{buildroot}/usr/lib/firmware/

%files common
/usr/lib/udev/rules.d/90-aic8800-mode-switch.rules
%config(noreplace) /etc/usb_modeswitch.d/1111:1111
/usr/lib/firmware/aic8800*

%changelog
* Sun Dec 20 2026 AscendXP <maintainer@example.com> - 1.0.3.1-2
- Disable SAE/WPA3 external-auth advertisement by default (sae_on=0) (patch WPA3, it never work for me even on windows and causing issues in Linux best to disable it)
- Keep SAE opt-in via module parameter for testing

* Sat Dec 06 2025 AscendXP <maintainer@example.com> - 1.0.1-1
- Initial Fedora COPR akmod packaging
- Add AIC8800 Wi-Fi, Bluetooth firmware loader, and ZLP quirk modules
- Package upstream firmware, udev rules, and USB modeswitch configuration
