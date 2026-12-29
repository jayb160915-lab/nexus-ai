import os
import threading
import json
import urllib.request
import urllib.error

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.utils import get_color_from_hex
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput

CHAT_API = "https://oai.aihorde.net/v1"
API_KEY = "0000000000"


def request_api(url, data=None):
    headers = {
        "Authorization": "Bearer " + API_KEY,
        "Content-Type": "application/json"
    }

    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=body,
        headers=headers
    )

    with urllib.request.urlopen(req, timeout=35) as response:
        return json.loads(response.read().decode("utf-8"))


class NexusApp(App):

    def build(self):
        self.title = "NEXUS AI"
        self.history = []
        self.busy = False

        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(9)
        )

        header = BoxLayout(
            size_hint_y=None,
            height=dp(55)
        )

        title = Label(
            text="[b]NEXUS[/b] [color=#648CFF]AI[/color]",
            markup=True,
            font_size=sp(24),
            halign="left"
        )

        title.bind(
            size=lambda obj, value:
            setattr(obj, "text_size", value)
        )

        self.status = Label(
            text="● Готов",
            color=get_color_from_hex("#54D69B"),
            font_size=sp(12),
            size_hint_x=None,
            width=dp(85)
        )

        header.add_widget(title)
        header.add_widget(self.status)
        root.add_widget(header)

        self.scroll = ScrollView()

        self.chat = GridLayout(
            cols=1,
            spacing=dp(10),
            padding=dp(5),
            size_hint_y=None
        )

        self.chat.bind(
            minimum_height=self.chat.setter("height")
        )

        self.scroll.add_widget(self.chat)
        root.add_widget(self.scroll)

        bottom = BoxLayout(
            size_hint_y=None,
            height=dp(55),
            spacing=dp(7)
        )

        self.input = TextInput(
            hint_text="Напиши сообщение...",
            multiline=False,
            font_size=sp(15),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.6, 0.6, 0.65, 1),
            background_normal="",
            background_active="",
            background_color=get_color_from_hex("#191E29"),
            padding=dp(12)
        )

        self.input.bind(
            on_text_validate=self.send
        )

        send_button = Button(
            text="➤",
            size_hint_x=None,
            width=dp(55),
            background_normal="",
            background_color=get_color_from_hex("#557DFF")
        )

        send_button.bind(on_release=self.send)

        bottom.add_widget(self.input)
        bottom.add_widget(send_button)
        root.add_widget(bottom)

        self.add_message(
            "Привет! Я NEXUS AI 8.1. Чем могу помочь?"
        )

        return root

    def add_message(self, text, user=False):
        label = Label(
            text=text,
            markup=False,
            size_hint_y=None,
            font_size=sp(15),
            color=get_color_from_hex("#FFFFFF"),
            halign="left",
            valign="middle",
            padding=dp(12)
        )

        label.text_size = (dp(310), None)

        label.bind(
            texture_size=lambda obj, value:
            setattr(obj, "height", value[1] + dp(24))
        )

        label.height = dp(60)

        label.canvas.before.clear()

        self.chat.add_widget(label)

        Clock.schedule_once(
            lambda dt: setattr(self.scroll, "scroll_y", 0),
            0.2
        )

    def send(self, *_):
        if self.busy:
            return

        text = self.input.text.strip()

        if not text:
            return

        self.input.text = ""
        self.add_message(text, True)

        self.history.append({
            "role": "user",
            "content": text
        })

        self.busy = True
        self.status.text = "● Думаю..."

        threading.Thread(
            target=self.worker,
            daemon=True
        ).start()

    def worker(self):
        try:
            payload = {
                "model": "auto",
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Ты NEXUS AI, разработанный проектом "
                            "ACROSS AIA. Отвечай на русском языке. "
                            "Не выдумывай факты."
                        )
                    }
                ] + self.history[-15:],
                "max_tokens": 700,
                "temperature": 0.7
            }

            result = request_api(
                CHAT_API + "/chat/completions",
                payload
            )

            answer = result["choices"][0]["message"]["content"]

            Clock.schedule_once(
                lambda dt: self.finish(answer)
            )

        except Exception as exc:
            error = str(exc)

            Clock.schedule_once(
                lambda dt: self.finish(
                    "Ошибка подключения: " + error
                )
            )

    def finish(self, answer):
        self.add_message(answer)

        self.history.append({
            "role": "assistant",
            "content": answer
        })

        self.busy = False
        self.status.text = "● Готов"


if __name__ == "__main__":
    NexusApp().run() 
