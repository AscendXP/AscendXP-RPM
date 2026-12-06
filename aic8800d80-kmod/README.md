# AIC8800D80 Fedora Akmod Packaging

This project provides Fedora akmod packaging for the **AIC8800D80 USB Wi-Fi and Bluetooth adapter**, supporting both standard Fedora and Fedora Atomic-based systems, including **Universal Blue and Bazzite**.

**Description:**
Out-of-tree AIC8800D80 Linux driver packaging with Wi-Fi support, Bluetooth firmware loading, USB ZLP quirk support, and firmware integration. Includes two package variants to support different MCU revisions:

- **Legacy MCU1 (`legacy-mcu1` branch):** Use if the driver log reports `chip_id=7, chip_mcu_id=1`.
- **Standard (`main` branch):** Use if the driver log reports `chip_mcu_id=0`.

Packages are built using Fedora's akmods framework, allowing kernel modules to be built for supported installed kernels without requiring DKMS.
- For more information, see the [upstream AIC8800D80 repository](https://github.com/shenmintao/aic8800d80).
## Installation (Fedora / RHEL Standard)

Enable the COPR repository and install the appropriate package:

```bash
sudo dnf copr enable ascendxps/AscendXP
```

**Legacy MCU1:**
```bash
sudo dnf install aic8800d80-legacy-mcu1-kmod
```

**Standard:**
```bash
sudo dnf install aic8800d80-kmod
```

## Installation (Fedora Atomic / Universal Blue / Bazzite)

Fedora Atomic, Universal Blue, and Bazzite systems use `rpm-ostree` for package layering.

Enable the COPR repository:

```bash
sudo curl -sL "https://copr.fedorainfracloud.org/coprs/ascendxps/AscendXP/repo/fedora-$(rpm -E %fedora)/ascendxps-AscendXP-fedora-$(rpm -E %fedora).repo" -o /etc/yum.repos.d/_copr_ascendxps-AscendXP.repo
```

Install the appropriate package:

**Legacy MCU1:**
```bash
sudo rpm-ostree install aic8800d80-legacy-mcu1-kmod
```

**Standard:**
```bash
sudo rpm-ostree install aic8800d80-kmod
```

**Reboot the system to apply the changes:**

```bash
systemctl reboot
```
## Credits

- **[shenmintao/aic8800d80](https://github.com/shenmintao/aic8800d80)** — Original AIC8800D80 Linux driver, firmware, USB configuration, and MCU1 legacy support.
