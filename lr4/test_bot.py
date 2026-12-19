import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import httpx

import main


class BotTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.enterContext(patch.object(main, "DB", Path(folder.name) / "db"))
        self.msg = SimpleNamespace(text="Bloodhail", reply_text=AsyncMock())
        self.update = SimpleNamespace(message=self.msg,
                                      effective_user=SimpleNamespace(id=1))

    def test_settings(self):
        main.settings(1, "GB")
        main.settings(1, "5")
        self.assertEqual(main.settings(1), (5, "GB"))
        self.assertEqual(main.settings(2), (3, "US"))

    async def test_artist(self):
        self.msg.text = "/artist Have a Nice Life"
        song = dict(artistName="Have a Nice Life", trackName="Bloodhail",
                    trackTimeMillis=338000, trackViewUrl="https://music.apple.com/")
        response = Mock()
        response.json.return_value = {"results": [song]}
        with patch("httpx.AsyncClient.get", return_value=response) as get:
            await main.search(self.update, SimpleNamespace(args=["Have", "a", "Nice", "Life"]))
            params = get.await_args.kwargs["params"]
            self.assertEqual(params["attribute"], "artistTerm")
            self.assertEqual(params["term"], "Have a Nice Life")
        self.assertIn("5:38", self.msg.reply_text.await_args.args[0])

    async def test_failure(self):
        with patch("httpx.AsyncClient.get", side_effect=httpx.ReadTimeout("test")):
            await main.search(self.update, None)
        self.assertIn("недоступен", self.msg.reply_text.await_args.args[0])

    async def test_empty(self):
        with patch("main.lookup", return_value=[]):
            await main.search(self.update, None)
        self.assertIn("Ничего", self.msg.reply_text.await_args.args[0])

    async def test_missing_query(self):
        self.msg.text = "/search"
        await main.search(self.update, SimpleNamespace(args=[]))
        self.assertIn("Введи", self.msg.reply_text.await_args.args[0])
