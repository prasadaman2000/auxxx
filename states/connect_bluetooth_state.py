import atexit
import pygame_gui
import pygame
from states.flow_state import FlowState
import subprocess
import threading
import time


class MockBluetooth:
    def __init__(self):
        self.devices = [
            ("A:B:C:D", "Speaker1"),
            ("D:E:F:G", "MyLaptop2"),
        ]

    def discover_devices(self, **kwargs):
        return self.devices


try:
    import bluetooth
except:
    print("bluetooth not available. using dummy data")
    bluetooth = MockBluetooth()


def find_devices(bt):
    nearby_devices = bt.discover_devices(lookup_names=True)
    print(f"Found {len(nearby_devices)} devices.")
    return nearby_devices


def connect_to_device(address):
    subprocess.run(["bluetoothctl", "connect", address], check=True)


def find_and_connect_to_device(address):
    subprocess.run(["bluetoothctl", "--timeout", "20", "scan", "on"], check=True)
    subprocess.run(["bluetoothctl", "pair", address], check=True)
    subprocess.run(["bluetoothctl", "trust", address], check=True)
    connect_to_device(address)


def disconnect_device(address):
    subprocess.run(["bluetoothctl", "remove", address], check=True)


def find_paired_devices():
    paired = []

    res = subprocess.run(
        ["bluetoothctl", "devices"], capture_output=True, text=True, check=True
    )

    for line in res.stdout.splitlines():
        parts = line.split(" ", 2)
        if len(parts) < 2:
            continue

        mac = parts[1]
        fallback_name = parts[2] if len(parts) > 2 else "Unknown"

        info = subprocess.run(
            ["bluetoothctl", "info", mac], capture_output=True, text=True
        ).stdout

        if "Paired: yes" in info:
            connected = "Connected: yes" in info
            name = fallback_name
            for info_line in info.splitlines():
                info_line = info_line.strip()
                if info_line.startswith("Name:"):
                    name = info_line.split(":", 1)[1].strip()
                    break
            paired.append((mac, name, connected))

    return paired


def forward_audio_to_address(address: str):
    address = address.replace(":", "_")
    print("running pactl")
    try:
        subprocess.run(
            [
                "pactl",
                "load-module",
                "module-alsa-source",
                "device=hw:HLMSC4,1",
                "source_name=cubilux_linein",
                "rate=48000",
                "channels=2",
            ]
        )
    except:
        pass
    result = subprocess.run(
        [
            "pactl",
            "load-module",
            "module-loopback",
            "source=cubilux_linein",
            f"sink=bluez_sink.{address}.a2dp_sink",
            "source_dont_move=true",
            "sink_dont_move=true",
            "latency_msec=150",
        ],
        capture_output=True,
        text=True,
    )

    print(result.stdout)

    return result.stdout.strip()


@atexit.register
def end_bt_fowrarding():
    print("ending forwarding")
    subprocess.run(["pactl", "unload-module", "module-loopback"])


singleton = None


class ConnectBluetoothState(FlowState):
    def __init__(self, dimensions, previous):
        global singleton
        if singleton:
            raise Exception("Cannot reconstruct ConnectBluetoothState singleton.")

        self.dimensions = dimensions

        self.manager = pygame_gui.UIManager(dimensions, "theme.json")
        super().common_init(dimensions, self.manager, previous)

        self.discover_devices_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((20, 20), (250, 30)),
            text=f"Discover devices",
            manager=self.manager,
        )
        self.available_devices = []
        self.paired_devices = []

        self.disconnect_buttons = []
        self.connect_buttons = []
        self.reconnect_buttons = []
        self.forward_audio_buttons = []

        self.end_forwarding_button = None
        self.forward_name = None

        self.available_needs_update = False
        self.disconnect_needs_update = False
        self.connected_poll_needs_update = False
        self.forward_was_started = False

        self.connection_failed_exception = None
        self.connection_failed_update = False

        threading.Thread(target=self.populate_disconnect_buttons, daemon=True).start()
        singleton = self

    def populate_disconnect_buttons(self):
        while True:
            self.paired_devices = find_paired_devices()
            self.disconnect_needs_update = True
            time.sleep(2)

    def discover_devices(self):
        self.available_devices = find_devices(bluetooth)
        self.available_needs_update = True

    def find_bluetooth_button_id(self, ui_element) -> tuple[str, str]:
        for button, address, name in self.connect_buttons:
            if button == ui_element:
                return (address, name)
        return ("", "")

    def find_disconnect_bluetooth_button_id(self, ui_element) -> tuple[str, str]:
        for address, name, button in self.disconnect_buttons:
            if button == ui_element:
                return (address, name)
        return ("", "")

    def find_reconnect_bluetooth_button_id(self, ui_element) -> tuple[str, str]:
        for address, name, button in self.reconnect_buttons:
            if button == ui_element:
                return (address, name)
        return ("", "")

    def find_forward_bluetooth_button_id(self, ui_element) -> tuple[str, str]:
        for address, name, button in self.forward_audio_buttons:
            if button == ui_element:
                return (address, name)
        return ("", "")

    def forward_audio_to_device(self, address, name):
        try:
            forward_audio_to_address(address)
            self.forward_was_started = True
            self.forward_name = name
        except:
            print(f"forward to {address} failed.")

    def find_and_connect_bluetooth_device(self, address, name):
        try:
            find_and_connect_to_device(address)
            self.available_devices = []
            self.available_needs_update = True
        except Exception as e:
            self.connection_failed_exception = e
            self.connection_failed_update = True

    def handle_event(self, event) -> FlowState:
        if event.ui_element == self.discover_devices_button:
            self.display_status("Discovering devices")
            threading.Thread(target=self.discover_devices, daemon=True).start()
            return self

        address, name = self.find_bluetooth_button_id(event.ui_element)
        if address != "":
            self.display_status(f"Connecting to {name}")
            threading.Thread(
                target=self.find_and_connect_bluetooth_device,
                args=(address, name),
                daemon=True,
            ).start()
            return self

        address, name = self.find_disconnect_bluetooth_button_id(event.ui_element)
        if address != "":
            self.display_status(f"Disconnecting from to {name}")
            threading.Thread(
                target=disconnect_device, args=(address,), daemon=True
            ).start()
            return self

        address, name = self.find_reconnect_bluetooth_button_id(event.ui_element)
        if address != "":
            self.display_status(f"Reconnecting to {name}")
            threading.Thread(
                target=connect_to_device, args=(address,), daemon=True
            ).start()
            return self

        address, name = self.find_forward_bluetooth_button_id(event.ui_element)
        if address != "":
            self.display_status(f"Forwarding audio to {name}")
            threading.Thread(
                target=self.forward_audio_to_device, args=(address, name), daemon=True
            ).start()
            return self

        if self.end_forwarding_button and (
            event.ui_element == self.end_forwarding_button
        ):
            try:
                end_bt_fowrarding()
                self.display_status(f"Ending forwarding to {self.forward_name}")
                self.end_forwarding_button.kill()
                self.end_forwarding_button = None
                self.forward_name = None
            except:
                self.display_status(f"Failed to end forwarding to {self.forward_name}")
            return self

        return super().common_events(event.ui_element)

    def update(self):
        if self.disconnect_needs_update:
            self.disconnect_needs_update = False
            for _, _, button in self.disconnect_buttons:
                button.kill()
            for _, _, button in self.reconnect_buttons:
                button.kill()
            for _, _, button in self.forward_audio_buttons:
                button.kill()
            if self.end_forwarding_button:
                self.end_forwarding_button.kill()

            self.disconnect_buttons = []
            self.reconnect_buttons = []
            self.forward_audio_buttons = []
            for idx, (address, name, connected) in enumerate(self.paired_devices):
                self.disconnect_buttons.append(
                    (
                        address,
                        name,
                        pygame_gui.elements.UIButton(
                            relative_rect=pygame.Rect(
                                (20, self.dimensions[1] - 35 * (idx + 1)),
                                (250, 30),
                            ),
                            text=f"Disconnect {name}",
                            manager=self.manager,
                        ),
                    )
                )

                if not connected:
                    self.reconnect_buttons.append(
                        (
                            address,
                            name,
                            pygame_gui.elements.UIButton(
                                relative_rect=pygame.Rect(
                                    (255, self.dimensions[1] - 35 * (idx + 1)),
                                    (250, 30),
                                ),
                                text=f"Reconnect {name}",
                                manager=self.manager,
                            ),
                        )
                    )
                else:
                    if self.forward_name != name:
                        self.forward_audio_buttons.append(
                            (
                                address,
                                name,
                                pygame_gui.elements.UIButton(
                                    relative_rect=pygame.Rect(
                                        (255, self.dimensions[1] - 35 * (idx + 1)),
                                        (250, 30),
                                    ),
                                    text=f"Forward to {name}",
                                    manager=self.manager,
                                ),
                            )
                        )
                    else:
                        self.end_forwarding_button = pygame_gui.elements.UIButton(
                            relative_rect=pygame.Rect(
                                (255, self.dimensions[1] - 35 * (idx + 1)),
                                (250, 30),
                            ),
                            text=f"Stop forwarding to {name}",
                            manager=self.manager,
                        )

        if self.available_needs_update:
            for button, _, _ in self.connect_buttons:
                button.kill()
            self.connect_buttons = []
            for idx, (address, name) in enumerate(self.available_devices):
                self.connect_buttons.append(
                    (
                        pygame_gui.elements.UIButton(
                            relative_rect=pygame.Rect((20, 55 + 35 * idx), (200, 30)),
                            text=f"{name}",
                            manager=self.manager,
                        ),
                        address,
                        name,
                    )
                )
            self.display_status(f"Found {len(self.available_devices)} devices.")
            self.available_needs_update = False

        if self.connection_failed_update:
            self.display_status(
                f"Failed to connect: {self.connection_failed_exception.__str__()}"
            )
            self.connection_failed_update = False

    def get_manager(self):
        return self.manager


def get_or_create(dimensions, previous) -> FlowState:
    global singleton
    if singleton:
        return singleton
    return ConnectBluetoothState(dimensions, previous)
