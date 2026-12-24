import pygame_gui
import pygame
import socket
from states.flow_state import FlowState
import threading

singleton = None

import soco


def find_sonos_speakers():
    discovered = soco.discover()
    if not discovered:
        return []

    return list(discovered)


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    finally:
        s.close()


class SonosState(FlowState):
    def __init__(self, dimensions, previous):
        global singleton
        if singleton:
            raise Exception("Cannot reconstruct SonosState singleton.")

        self.manager = pygame_gui.UIManager(dimensions, "theme.json")
        self.dimensions = dimensions
        super().common_init(dimensions, self.manager, previous)

        self.discover_devices_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((20, 20), (280, 30)),
            text=f"Discover Sonos devices",
            manager=self.manager,
        )

        self.discovered_update = False
        self.discovered_devices = []
        self.discovered_device_buttons = []

        singleton = self

    def discover_devices(self):
        self.discovered_devices = find_sonos_speakers()
        self.discovered_update = True

    def handle_event(self, event) -> FlowState:
        if event.ui_element == self.discover_devices_button:
            self.display_status("discovering sonos devices")
            threading.Thread(target=self.discover_devices).start()
            return self

        return super().common_events(event.ui_element)

    def get_manager(self):
        return self.manager

    def update(self):
        if self.discovered_update:
            for button, _ in self.discovered_device_buttons:
                button.kill()

            for idx, device in enumerate(self.discovered_devices):
                self.discovered_device_buttons.append(
                    (
                        pygame_gui.elements.UIButton(
                            relative_rect=pygame.Rect((20, 55 + 35 * idx), (200, 30)),
                            text=f"{device.player_name}",
                            manager=self.manager,
                        ),
                        device,
                    )
                )
            self.discovered_update = False


def get_or_create(dimensions, previous: FlowState) -> FlowState:
    global singleton
    if singleton:
        return singleton
    return SonosState(dimensions, previous)
