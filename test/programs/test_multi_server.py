import argparse
import os
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import AsyncMock, MagicMock, patch

from MultiServer import (
    Client, Context, ServerCommandProcessor, main, max_say_length,
    process_client_cmd,  # pyright: ignore[reportUnknownVariableType]
)


class TestResolvePlayerName(unittest.TestCase):
    def test_resolve(self) -> None:
        p = ServerCommandProcessor(Context("", 0, "", "", 0, 0, False))
        p.ctx.player_names = {
            (1, 1): "AAA",
            (1, 2): "aBc",
            (1, 3): "abC",
        }
        assert not p.resolve_player("abc"), "ambiguous name entry shouldn't resolve to player"
        assert not p.resolve_player("Abc"), "ambiguous name entry shouldn't resolve to player"
        assert p.resolve_player("aBc") == (1, 2, "aBc"), "matching case resolve"
        assert p.resolve_player("abC") == (1, 3, "abC"), "matching case resolve"
        assert not p.resolve_player("aB"), "partial name shouldn't resolve to player"
        assert not p.resolve_player("abCD"), "incorrect name shouldn't resolve to player"

        p.ctx.player_names = {
            (1, 1): "aaa",
            (1, 2): "abc",
            (1, 3): "abC",
        }
        assert p.resolve_player("abc") == (1, 2, "abc"), "matching case resolve"
        assert not p.resolve_player("Abc"), "ambiguous name entry shouldn't resolve to player"
        assert not p.resolve_player("aBc"), "ambiguous name entry shouldn't resolve to player"
        assert p.resolve_player("abC") == (1, 3, "abC"), "matching case resolve"

        p.ctx.player_names = {
            (1, 1): "AbcdE",
            (1, 2): "abc",
            (1, 3): "abCD",
        }
        assert p.resolve_player("abc") == (1, 2, "abc"), "matching case resolve"
        assert p.resolve_player("abC") == (1, 2, "abc"), "case insensitive resolves when 1 match"
        assert p.resolve_player("Abc") == (1, 2, "abc"), "case insensitive resolves when 1 match"
        assert p.resolve_player("ABC") == (1, 2, "abc"), "case insensitive resolves when 1 match"
        assert p.resolve_player("abcd") == (1, 3, "abCD"), "case insensitive resolves when 1 match"
        assert not p.resolve_player("aB"), "partial name shouldn't resolve to player"


class TestSayLength(unittest.IsolatedAsyncioTestCase):
    async def say(self, text: str) -> tuple[AsyncMock, MagicMock]:
        ctx = Context("", 0, "", "", 0, 0, False)
        ctx.send_msgs = send_msgs = AsyncMock()
        client = Client(MagicMock(), ctx)
        client.auth = True
        client.messageprocessor = messageprocessor = MagicMock()
        await process_client_cmd(ctx, client, {"cmd": "Say", "text": text})
        return send_msgs, messageprocessor

    async def test_say_at_limit(self) -> None:
        send_msgs, messageprocessor = await self.say("a" * max_say_length)
        messageprocessor.assert_called_once()
        send_msgs.assert_not_called()

    async def test_say_over_limit(self) -> None:
        send_msgs, messageprocessor = await self.say("a" * (max_say_length + 1))
        messageprocessor.assert_not_called()
        self.assertEqual(send_msgs.call_args.args[1][0]["cmd"], "InvalidPacket")


def _server_args(**overrides: object) -> argparse.Namespace:
    args = argparse.Namespace(
        host="127.0.0.1",
        port=0,
        server_password=None,
        password=None,
        location_check_points=1,
        hint_cost=10,
        disable_item_cheat=False,
        release_mode="disabled",
        collect_mode="disabled",
        countdown_mode="auto",
        remaining_mode="disabled",
        auto_shutdown=0,
        compatibility=2,
        log_network=False,
        loglevel="critical",
        logtime=False,
        multidata="seed.archipelago",
        use_embedded_options=False,
        disable_save=False,
        savefile=None,
        cert=None,
        cert_key=None,
    )
    for key, value in overrides.items():
        setattr(args, key, value)
    return args


class TestSavefileOption(unittest.IsolatedAsyncioTestCase):
    async def _run_main(self, args: argparse.Namespace) -> Context:
        captured: list[Context] = []
        original_init_save = Context.init_save

        def fake_load(ctx: Context, multidatapath: str, use_embedded_server_options: bool = False) -> None:
            ctx.data_filename = multidatapath

        def init_save_and_stop(ctx: Context, enabled: bool = True) -> None:
            original_init_save(ctx, enabled)
            captured.append(ctx)
            ctx.exit_event.set()

        async def fake_console(ctx: Context) -> None:
            await ctx.exit_event.wait()

        with patch.object(Context, "load", fake_load), \
                patch.object(Context, "init_save", init_save_and_stop), \
                patch.object(Context, "_start_async_saving"), \
                patch("MultiServer.websockets.serve", new=AsyncMock()), \
                patch("MultiServer.console", fake_console), \
                patch("MultiServer.Utils.init_logging"):
            await main(args)

        self.assertEqual(len(captured), 1)
        return captured[0]

    async def test_main_uses_explicit_savefile(self) -> None:
        with TemporaryDirectory() as tmp:
            data_filename = os.path.join(tmp, "seed.archipelago")
            default_save = os.path.join(tmp, "seed.apsave")
            custom_save = os.path.join(tmp, "session-a", "chosen.apsave")
            os.makedirs(os.path.dirname(custom_save))

            ctx = await self._run_main(_server_args(multidata=data_filename, savefile=custom_save))

            self.assertTrue(ctx.saving)
            self.assertTrue(ctx.save(now=True))
            self.assertTrue(os.path.isfile(custom_save))
            self.assertFalse(os.path.exists(default_save))

    async def test_main_uses_default_savefile_when_unset(self) -> None:
        with TemporaryDirectory() as tmp:
            data_filename = os.path.join(tmp, "seed.archipelago")
            default_save = os.path.join(tmp, "seed.apsave")

            ctx = await self._run_main(_server_args(multidata=data_filename, savefile=None))

            self.assertTrue(ctx.saving)
            self.assertTrue(ctx.save(now=True))
            self.assertTrue(os.path.isfile(default_save))

    async def test_main_disable_save_skips_writes(self) -> None:
        with TemporaryDirectory() as tmp:
            data_filename = os.path.join(tmp, "seed.archipelago")
            default_save = os.path.join(tmp, "seed.apsave")
            custom_save = os.path.join(tmp, "chosen.apsave")

            ctx = await self._run_main(_server_args(
                multidata=data_filename,
                savefile=custom_save,
                disable_save=True,
            ))

            self.assertFalse(ctx.saving)
            self.assertFalse(ctx.save())
            self.assertFalse(os.path.exists(custom_save))
            self.assertFalse(os.path.exists(default_save))
