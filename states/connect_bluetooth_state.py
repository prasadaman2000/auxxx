import pygame_gui
import pygame
from states.flow_state import FlowState
import subprocess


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


singleton = None


class ConnectBluetoothState(FlowState):
    def __init__(self, dimensions, previous):
        global singleton
        if singleton:
            raise Exception("Cannot reconstruct ConnectBluetoothState singleton.")

        self.dimensions = dimensions

        self.manager = pygame_gui.UIManager(dimensions)
        super().common_init(dimensions, self.manager, previous)

        self.bluetooth_buttons = []

        self.discover_devices_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((20, 20), (250, 30)),
            text=f"Discover devices",
            manager=self.manager,
        )

        self.paired_device = None

        singleton = self

    def discover_devices(self):
        for button, _, _ in self.bluetooth_buttons:
            button.kill()
        self.bluetooth_buttons = []

        devices = find_devices(bluetooth)

        for idx, (address, name) in enumerate(devices):
            self.bluetooth_buttons.append(
                (
                    pygame_gui.elements.UIButton(
                        relative_rect=pygame.Rect((20, 55 + 35 * idx), (100, 30)),
                        text=f"{name}",
                        manager=self.manager,
                    ),
                    address,
                    name,
                )
            )

    def find_bluetooth_button_id(self, ui_element) -> tuple[str, str]:
        for button, address, name in self.bluetooth_buttons:
            if button == ui_element:
                return (address, name)
        return ("", "")

    def connect_bluetooth_device(self, address):
        print(f"pairing to {address}")
        subprocess.run(["bluetoothctl", "--timeout", "10", "scan", "on"], check=True)

        subprocess.run(["bluetoothctl", "pair", address], check=True)
        subprocess.run(["bluetoothctl", "trust", address], check=True)
        subprocess.run(["bluetoothctl", "connect", address], check=True)

        # proc = subprocess.Popen(
        #     ["bluetoothctl"],
        #     stdin=subprocess.PIPE,
        #     stdout=subprocess.PIPE,
        #     stderr=subprocess.STDOUT,
        #     text=True,
        #     bufsize=1,
        # )

        # def send(cmd):
        #     proc.stdin.write(f"{cmd}\n")
        #     proc.stdin.flush()

        # send("power on")
        # send("agent NoInputNoOutput")
        # send(f"pair {address}")

        # session_cmds = (
        #     f"agent NoInputNoOutput\n"
        #     f"default-agent\n"
        #     f"pair {address}\n"
        #     f"trust {address}\n"
        #     f"connect {address}\n"
        #     f"quit\n"
        # )
        # subprocess.run(["bluetoothctl"], input=session_cmds, text=True, check=True)
        # print(f"paired to {address}")

    def handle_event(self, event) -> FlowState:
        if event.ui_element == self.discover_devices_button:
            self.discover_devices()
            return self

        address, name = self.find_bluetooth_button_id(event.ui_element)

        if address != "":
            self.connect_bluetooth_device(address)

        return super().common_events(event.ui_element)

    def get_manager(self):
        return self.manager


def get_or_create(dimensions, previous) -> FlowState:
    global singleton
    if singleton:
        return singleton
    return ConnectBluetoothState(dimensions, previous)
