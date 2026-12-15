#!/usr/bin/env python3

import os
import sys
import time
import signal
import select
import subprocess
import datetime
import dbus
import dbus.service
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib

UUID = "00001101-0000-1000-8000-00805f9b34fb"
PATH = "/org/jolla/ptt/spp"
DEVICE = os.environ["PTT_DEVICE"]
RECEIVER = "com.loudtalks/com.zello.ui.PttButtonReceiver"

pressed = False
stopping = False
active_loop = None

def log(message):
    print(datetime.datetime.now().strftime("%H:%M:%S"),
          message, flush=True)

def ptt_event(state):
    global pressed
    if state == pressed:
        return

    action = "com.zello.ptt.down" if state else "com.zello.ptt.up"

    if state:
        pressed = True

    result = subprocess.run(
        ["appsupport-attach", "am", "broadcast",
         "-a", action, "-n", RECEIVER],
        capture_output=True, text=True, timeout=10
    )

    output = result.stdout + result.stderr
    if result.returncode != 0 or "Broadcast completed" not in output:
        raise RuntimeError(output.strip() or "Broadcast failed")

    pressed = state
    log("ZELLO DOWN" if state else "ZELLO UP")

def release():
    if pressed:
        try:
            ptt_event(False)
        except Exception as e:
            log("RELEASE ERROR: " + str(e))

def stop(signum, frame):
    global stopping
    stopping = True
    if active_loop is not None:
        active_loop.quit()

signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGINT, stop)

DBusGMainLoop(set_as_default=True)

class Profile(dbus.service.Object):

    def __init__(self, bus, loop):
        super().__init__(bus, PATH)
        self.loop = loop
        self.handle = None
        self.watch = None
        self.buffer = b""

    @dbus.service.method("org.bluez.Profile1",
                         in_signature="", out_signature="")
    def Release(self):
        log("Profile released")
        self.loop.quit()

    @dbus.service.method("org.bluez.Profile1",
                         in_signature="oha{sv}", out_signature="")
    def NewConnection(self, device, fd, properties):
        handle = fd.take()

        if str(device) != DEVICE or self.handle is not None:
            os.close(handle)
            return

        self.handle = handle
        os.set_blocking(handle, False)

        self.watch = GLib.io_add_watch(
            handle,
            GLib.IO_IN | GLib.IO_HUP |
            GLib.IO_ERR | GLib.IO_NVAL,
            self.read_data
        )

        log("Inrico connected")

    def read_data(self, source, condition):
        try:
            if condition & GLib.IO_IN:
                try:
                    data = os.read(self.handle, 4096)
                except BlockingIOError:
                    return True

                if not data:
                    raise ConnectionError("Connection closed")

                self.buffer += data

                while len(self.buffer) >= 6:
                    if self.buffer.startswith(b"+PTT=P"):
                        ptt_event(True)
                        self.buffer = self.buffer[6:]
                    elif self.buffer.startswith(b"+PTT=R"):
                        ptt_event(False)
                        self.buffer = self.buffer[6:]
                    else:
                        self.buffer = self.buffer[1:]

            if condition & (GLib.IO_HUP |
                            GLib.IO_ERR | GLib.IO_NVAL):
                raise ConnectionError("Bluetooth disconnected")

            return True

        except Exception as e:
            log(str(e))
            self.watch = None
            self.loop.quit()
            return False

    @dbus.service.method("org.bluez.Profile1",
                         in_signature="o", out_signature="")
    def RequestDisconnection(self, device):
        log("Disconnect requested")
        self.close()
        self.loop.quit()

    def close(self):
        if self.watch is not None:
            GLib.source_remove(self.watch)
            self.watch = None

        if self.handle is not None:
            os.close(self.handle)
            self.handle = None

        release()

def session():
    global active_loop
    bus = dbus.SystemBus(private=True)
    loop = GLib.MainLoop()
    active_loop = loop
    profile = Profile(bus, loop)
    registered = False

    manager = dbus.Interface(
        bus.get_object("org.bluez", "/org/bluez"),
        "org.bluez.ProfileManager1"
    )

    device = dbus.Interface(
        bus.get_object("org.bluez", DEVICE),
        "org.bluez.Device1"
    )

    options = {
        "Name": dbus.String("Jolla PTT SPP"),
        "Role": dbus.String("client"),
        "Channel": dbus.UInt16(1),
        "RequireAuthentication": dbus.Boolean(True),
        "AutoConnect": dbus.Boolean(False)
    }

    def connect_ok():
        log("ConnectProfile OK")

    def connect_error(error):
        log("ConnectProfile ERROR: " + str(error))
        loop.quit()

    try:
        manager.RegisterProfile(PATH, UUID, options)
        registered = True
        log("SPP profile registered")

        device.ConnectProfile(
            UUID,
            reply_handler=connect_ok,
            error_handler=connect_error,
            timeout=30
        )

        loop.run()

    finally:
        profile.close()

        if registered:
            try:
                manager.UnregisterProfile(PATH)
            except dbus.DBusException:
                pass

        profile.remove_from_connection()
        bus.close()
        active_loop = None

log("Jolla PTT Bridge v0.4 - BlueZ / Zello")

try:
    while not stopping:
        try:
            if pressed:
                ptt_event(False)

            session()

        except Exception as e:
            log("ERROR: " + str(e))

        if not stopping:
            log("Reconnecting in 3 seconds")
            time.sleep(3)

except KeyboardInterrupt:
    pass

finally:
    release()
    log("Bridge stopped")
