# Artitux Full — Custom Launcher + Kernel Module

Artitux Full packages `/usr/bin/artitux` and the Artitux akmod module for Fedora, Universal Blue, Fedora Atomic Desktop, and Bazzite.

For more information, documentation, and upstream updates, visit the [Artitux repository](https://github.com/Lumice/artitux).

## COPR package names

```text
artitux              launcher only
artitux-kmod         akmod kernel module package
artitux-kmod-common  systemd service + polkit rule
artitux-full         installs everything
```

For the complete setup, install `artitux-full`.

## Fedora / RHEL

```bash
sudo dnf copr enable ascendxps/AscendXP
sudo dnf install artitux-full
```

## Fedora Atomic / Universal Blue / Bazzite

```bash
sudo curl -sL https://copr.fedorainfracloud.org/coprs/ascendxps/AscendXP/repo/fedora-$(rpm -E %fedora)/ascendxps-AscendXP-fedora-$(rpm -E %fedora).repo \
  -o /etc/yum.repos.d/_copr_ascendxps-AscendXP.repo

sudo rpm-ostree install artitux-full
systemctl reboot
```

## Use

Steam launch options:

```text
artitux %command%
```

Use the same command in other launchers that support launch options.

## Credits

- **[Lumice](https://github.com/Lumice)** — original Artitux project and kernel module development.
- **AscendXP** — Fedora/COPR packaging and launcher integration.
