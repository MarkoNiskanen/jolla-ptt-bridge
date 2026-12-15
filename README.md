# Jolla PTT Bridge 0.4.0 – tested release

Original tested setup: Jolla Phone 2026, Sailfish OS 5.2, Inrico B02PTT-A522 and Zello. Locked-screen operation, reconnect and boot startup worked. The configurable RPM variant was also tested successfully on this device, including locked screen, reconnect and reboot. Other devices and uninstall/restore remain untested.

## Building the RPM package

On the tested Jolla device, install the build tools as root:

```sh
devel-su
pkcon install rpm-build
exit
```

Download and extract the GitHub source archive. In the extracted directory, build as a regular user:

```sh
sh build.sh
```

Output: `rpmbuild/RPMS/noarch/jolla-ptt-bridge-0.4.0-2.noarch.rpm`.

The spec disables static archive stripping because BusyBox xargs lacks `-d`; this package contains no compiled binaries. Verify dependencies on other targets. The RPM includes the MIT license and both language versions of the documentation. The RPM is unsigned. Release 2 has passed the RPM installation dry run; functional testing of this rebuilt package is still pending.

This project is licensed under the [MIT License](LICENSE).

## Installation

Back up the existing installation before replacing it. Stop it with `systemctl disable --now jolla-ptt.service`. Install the built RPM as root with `pkcon install-local /path/to/package.rpm`. Pair the accessory in Sailfish. Find its path using `busctl tree org.bluez` and set PTT_DEVICE in /etc/jolla-ptt.conf. Open Zello and run `systemctl start jolla-ptt.service`. Inspect `journalctl -u jolla-ptt.service -f`. Test press/release, locked screen and power-cycle reconnect before enabling boot startup with `systemctl enable jolla-ptt.service`.

## Architecture and limitations
BlueZ ProfileManager1 registers an authenticated SPP client (UUID 1101, channel 1). ASCII +PTT=P/R maps to explicit com.zello.ptt.down/up broadcasts to com.loudtalks/com.zello.ui.PttButtonReceiver via appsupport-attach. The profile is registered again after a three-second retry delay. The root service does not force AppSupport startup. The bridge has no network service; Zello may require networking. Release on disconnect is best effort; microphone routing is unverified. OS and app updates may break compatibility.

## Backup and removal
Keep the RPM, source, /etc/jolla-ptt.conf and original private backup separately from standard Sailfish backups. Stop and disable the service, then `pkcon remove jolla-ptt-bridge`. To restore the original installation, inspect and extract your original backup archive as root into /, run `systemctl daemon-reload` and `systemctl enable --now jolla-ptt.service`. Do not publish the original archive containing your Bluetooth MAC address.
