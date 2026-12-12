import pygame_gui
import pygame
from states.flow_state import FlowState

singleton = None


class ConnectBluetoothState(FlowState):
    def __init__(self, dimensions, previous):
        global singleton
        if singleton:
            raise Exception("Cannot reconstruct ConnectBluetoothState singleton.")

        self.previous = previous
        self.dimensions = dimensions

        self.manager = pygame_gui.UIManager(dimensions)
        super().common_init(dimensions, self.manager)

        self.bluetooth_buttons = []
        for idx in range(10):
            self.bluetooth_buttons.append(
                pygame_gui.elements.UIButton(
                    relative_rect=pygame.Rect((20, 20 + 35 * idx), (100, 30)),
                    text=f"Device {idx}",
                    manager=self.manager,
                )
            )

        self.back_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((350, 275), (100, 50)),
            text="Previous",
            manager=self.manager,
        )

        singleton = self

    def find_bluetooth_button_id(self, ui_element) -> int | None:
        for idx, button in enumerate(self.bluetooth_buttons):
            if button == ui_element:
                return idx
        return None

    def handle_event(self, event) -> FlowState:
        bluetooth_button_idx = self.find_bluetooth_button_id(event.ui_element)

        if bluetooth_button_idx is not None:
            print(f"clicked on button for device {bluetooth_button_idx}")

        super().common_events(event.ui_element)
        return self

    def get_manager(self):
        return self.manager


def get_or_create(dimensions, previous) -> FlowState:
    global singleton
    if singleton:
        return singleton
    return ConnectBluetoothState(dimensions, previous)
