%global __brp_strip_static_archive %{nil}
Name: jolla-ptt-bridge
Version: 0.4.0
Release: 2
Summary: Bluetooth PTT bridge for Zello on Sailfish OS
License: MIT
BuildArch: noarch
Requires: python3-base
Requires: python3-dbus
Requires: python3-gobject
Requires: bluez5
Requires: systemd
Requires: /usr/sbin/appsupport-attach
Source0: ptt-bridge-v04.py
Source1: jolla-ptt.service
Source2: jolla-ptt.conf
Source3: README-fi.md
Source4: README-en.md
Source5: LICENSE
%description
Local BlueZ SPP to Zello broadcast bridge.
%install
install -Dm644 %{SOURCE5} %{buildroot}/usr/share/licenses/%{name}/LICENSE
install -Dm755 %{SOURCE0} %{buildroot}/opt/jolla-ptt/ptt-bridge-v04.py
install -Dm644 %{SOURCE1} %{buildroot}/etc/systemd/system/jolla-ptt.service
install -Dm644 %{SOURCE2} %{buildroot}/etc/jolla-ptt.conf
install -Dm644 %{SOURCE3} %{buildroot}/usr/share/doc/%{name}/README-fi.md
install -Dm644 %{SOURCE4} %{buildroot}/usr/share/doc/%{name}/README-en.md
%post
systemctl daemon-reload || :
%preun
if [ "$1" = 0 ]; then
 systemctl disable --now jolla-ptt.service || :
fi
%postun
systemctl daemon-reload || :
%files
%license /usr/share/licenses/%{name}/LICENSE
%license /usr/share/licenses/%{name}/LICENSE
/opt/jolla-ptt/ptt-bridge-v04.py
/etc/systemd/system/jolla-ptt.service
%config(noreplace) /etc/jolla-ptt.conf
/usr/share/doc/%{name}/README-fi.md
/usr/share/doc/%{name}/README-en.md
