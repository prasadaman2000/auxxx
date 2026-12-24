from http.server import BaseHTTPRequestHandler, HTTPServer
import subprocess
import sounddevice as sd

import atexit
import pygame_gui
import pygame
import socket
from states.flow_state import FlowState
import threading

singleton = None

import soco

PORT = 8080
DEVICE_NAME = "cubilux"
MOCK = False


class MockSpeaker:
    def __init__(self):
        self.player_name = "Bedroom"


def find_sonos_speakers():
    discovered = soco.discover()
    if not discovered:
        return [] if not MOCK else [MockSpeaker()]

    return list(discovered)


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    finally:
        s.close()


class AudioStreamHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/stream.mp3":
            self.send_response(404)
            self.end_headers()
            return

        self.send_response(200)
        self.send_header("Content-Type", "audio/mpeg")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()

        ffmpeg_cmd = [
            "ffmpeg",
            "-f",
            "s16le",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-i",
            "pipe:0",
            "-f",
            "mp3",
            "-b:a",
            "192k",
            "-fflags",
            "nobuffer",
            "pipe:1",
        ]

        process = subprocess.Popen(
            ffmpeg_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )

        def audio_callback(indata, frames, time, status):
            if process.poll() is None:
                try:
                    process.stdin.write(indata.tobytes())
                except BrokenPipeError:
                    pass

        try:
            with sd.InputStream(
                samplerate=48000,
                channels=2,
                dtype="int16",
                device=0,
                callback=audio_callback,
            ):
                while True:
                    mp3_chunk = process.stdout.read(4096)
                    if not mp3_chunk:
                        break
                    self.wfile.write(mp3_chunk)
        except (BrokenPipeError, ConnectionResetError):
            print("Sonos disconnected from the stream.")
        finally:
            process.terminate()


def find_cubilux_input():
    for idx, device in enumerate(sd.query_devices()):
        if (
            DEVICE_NAME.lower() in device["name"].lower()
            and device["max_input_channels"] > 0
        ):
            channels = min(2, device["max_input_channels"])
            samplerate = int(device["default_samplerate"])
            print(
                f"Found input device [{idx}]: {device['name']} ({samplerate}Hz, {channels}ch)"
            )
            return idx, samplerate, channels
    raise RuntimeError(
        f"Could not find an input device matching '{DEVICE_NAME}'. "
        f"Available devices:\n{sd.query_devices()}"
    )


def get_server():
    server = HTTPServer(("0.0.0.0", PORT), AudioStreamHandler)
    print(f"Serving audio stream on port {PORT}...")
    return server


def start_server(server: HTTPServer):
    server.serve_forever()


def start_server_for_speaker(speaker):
    server = get_server()

    threading.Thread(target=start_server, args=(server,), daemon=True).start()

    local_ip = get_local_ip()
    stream_url = f"x-rincon-mp3radio://{local_ip}:{PORT}/stream.mp3"
    speaker.play_uri(stream_url, title="Cubilux Line-In")

    return server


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

        self.server = None
        self.current_speaker = None
        self.server_updated = False

        self.disconnect_button = None

        atexit.register(self.stop_server)

        singleton = self

    def find_speaker_from_button(self, ui_element):
        for button, device in self.discovered_device_buttons:
            if button == ui_element:
                return device
        return None

    def start_server_on_speaker(self, speaker):
        self.current_speaker = speaker
        if not MOCK:
            self.server = start_server_for_speaker(speaker)
        self.server_updated = True

    def stop_server(self):
        if not MOCK and self.current_speaker and self.server:
            self.current_speaker.stop()
            self.server.shutdown()
            self.server.server_close()
            self.server = None
        self.current_speaker = None
        self.server_updated = True

    def discover_devices(self):
        self.discovered_devices = find_sonos_speakers()
        self.discovered_update = True

    def handle_event(self, event) -> FlowState:
        if event.ui_element == self.discover_devices_button:
            try:
                if not MOCK:
                    find_cubilux_input()
                self.display_status("discovering sonos devices")
            except Exception as e:
                self.display_status(f"{e.__str__()}")

            threading.Thread(target=self.discover_devices, daemon=True).start()
            return self

        if (
            self.disconnect_button is not None
            and event.ui_element == self.disconnect_button
        ):
            self.stop_server()
            self.disconnect_button.kill()
            self.disconnect_button = None
            return self

        speaker = self.find_speaker_from_button(event.ui_element)
        if speaker:
            threading.Thread(
                target=self.start_server_on_speaker, args=(speaker,), daemon=True
            ).start()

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
            if len(self.discovered_device_buttons) == 0:
                self.display_status("No devices found.")
            self.discovered_update = False

        if self.server_updated:
            if self.disconnect_button:
                self.disconnect_button.kill()
            if self.current_speaker:
                self.disconnect_button = pygame_gui.elements.UIButton(
                    relative_rect=pygame.Rect(
                        (20, self.dimensions[1] - 35),
                        (250, 30),
                    ),
                    text=f"Disconnect {self.current_speaker.player_name}",
                    manager=self.manager,
                )


def get_or_create(dimensions, previous: FlowState) -> FlowState:
    global singleton
    if singleton:
        return singleton
    return SonosState(dimensions, previous)
