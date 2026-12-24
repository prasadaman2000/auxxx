from abc import ABC, abstractmethod
from datetime import datetime
import pygame
import pygame_gui
import subprocess


class FlowState(ABC):
    def common_init(self, dimensions, manager, previous):
        d_x, _ = dimensions
        self.previous = previous
        self.exit_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((d_x - 80, 10), (60, 30)),
            text="QUIT",
            manager=manager,
        )
        self.status_box = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect((d_x - 370, 50), (350, 100)),
            html_text="",
            manager=manager,
            object_id=pygame_gui.core.ObjectID(object_id="#status_box"),
        )

        if previous:
            self.previous_button = pygame_gui.elements.UIButton(
                relative_rect=pygame.Rect((d_x - 150, 10), (60, 30)),
                text="PREV",
                manager=manager,
            )

    def common_events(self, ui_button):
        if ui_button == self.exit_button:
            # subprocess.Popen(["sudo", "shutdown", "now"])
            exit(0)
        elif ui_button == self.previous_button:
            return self.previous
        return self

    def display_status(self, new_text):
        now = datetime.now()
        formatted_timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
        txt = f"{formatted_timestamp}\n{new_text}"

        self.status_box.set_text(txt)

    @abstractmethod
    def get_manager(self) -> pygame_gui.UIManager:
        pass

    @abstractmethod
    def update(self):
        pass

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> "FlowState":
        pass
