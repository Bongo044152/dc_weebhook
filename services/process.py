from .clock import *
from typing import Callable
from typing import Dict, Any, Union, List
import json, requests

class ProcessUnit:
    def __init__(self, callback: Callable[[], Dict[str, Any]], clock: BaseClock) -> None:
        assert isinstance(clock, BaseClock), "clock must be a BaseClock instance"
        self.clock = clock
        self.callback = callback

    def run(self) -> None:
        self.clock.start_point()
        while True:
            self.clock.sleep()
            message = self.callback()
            self._post_out(message)

    def _load_config(self, path: str) -> list[str]:
        with open(path, "r") as f:
            return json.load(f)
    
    def _post_out(self, body: Union[List[Dict[str,Any]],Dict[str, Any]]):
        conf: list[str] = self._load_config("bot.json")
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        if isinstance(body, list):
            body_list = body
        else:
            body_list = [body]

        for bot_url in conf:
            for item in body_list:
                if item.get("content"):
                    assert len(item["content"]) <= 2000, "field content: the message contents (up to 2000 characters)"
                if item.get("embeds"):
                    assert isinstance(item["embeds"], list), "field embeds: array of up to 10 embed objects"
                    assert len(item["embeds"]) <= 10, "field embeds: array of up to 10 embed objects"
                resp = requests.post(bot_url, json=item, headers=headers)
                resp.raise_for_status()
                time.sleep(1)
