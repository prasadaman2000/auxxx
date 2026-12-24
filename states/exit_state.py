import pygame_gui
import pygame
from states.flow_state import FlowState
import subprocess
import threading
import time

singleton = None


def reboot():
    time.sleep(3)
    subprocess.Popen(["sudo", "reboot", "now"])


def shutdown():
    time.sleep(3)
    subprocess.Popen(["sudo", "shutdown", "now"])


class ExitState(FlowState):
    def __init__(self, dimensions, previous):
        global singleton
        if singleton:
            raise Exception("Cannot reconstruct ExitState singleton.")

        self.manager = pygame_gui.UIManager(dimensions, "theme.json")
        super().common_init(dimensions, self.manager, previous)

        self.reboot_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((15, 20), (250, 40)),
            text="Reboot",
            manager=self.manager,
        )

        self.shutdown_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((15, 70), (250, 40)),
            text="Shutdown",
            manager=self.manager,
        )

        self.restart_app = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((15, 120), (250, 40)),
            text="Restart and update app",
            manager=self.manager,
        )

        singleton = self

    def handle_event(self, event) -> FlowState:
        if event.ui_element == self.restart_app:
            exit(0)
        elif event.ui_element == self.shutdown_button:
            self.display_status("Shutting down in 3 seconds.")
            threading.Thread(target=shutdown).start()
            return self
        elif event.ui_element == self.reboot_button:
            self.display_status("Rebooting in 3 seconds.")
            threading.Thread(target=reboot).start()
            return self

        return super().common_events(event.ui_element)

    def get_manager(self):
        return self.manager

    def update(self):
        pass


def get_or_create(dimensions, previous: FlowState) -> FlowState:
    global singleton
    if singleton:
        return singleton
    return ExitState(dimensions, previous)
