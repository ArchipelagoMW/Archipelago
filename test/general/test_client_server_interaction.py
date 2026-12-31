import asyncio
import unittest

from CommonClient import CommonContext
from NetUtils import Endpoint
from Utils import get_intended_text, get_input_text_from_response


class TestClient(unittest.TestCase):
    def test_autofill_hint_from_fuzzy_hint(self) -> None:
        tests = (
            ("item", ["item1", "item2"]),  # Multiple close matches
            ("itm", ["item1", "item21"]),  # No close match, multiple option
            ("item", ["item1"]),  # No close match, single option
            ("item", ["\"item\" 'item' (item)"]),  # Testing different special characters
        )

        for input_text, possible_answers in tests:
            item_name, usable, response = get_intended_text(input_text, possible_answers)
            self.assertFalse(usable, "This test must be updated, it seems get_fuzzy_results behavior changed")

            hint_command = get_input_text_from_response(response, "!hint")
            self.assertIsNotNone(hint_command,
                                 "The response to fuzzy hints is no longer recognized by the hint autofill")
            self.assertEqual(hint_command, f"!hint {item_name}",
                             "The hint command autofilled by the response is not correct")


class TestClientDisconnectWhileAwaitingInput(unittest.IsolatedAsyncioTestCase):
    class FakeSocket:
        open = True
        closed = False

        async def close(self) -> None:
            self.open = False
            self.closed = True

    async def _disconnect_while_prompted(self, prompt: str) -> CommonContext:
        ctx = CommonContext(None, None)
        ctx.server = Endpoint(self.FakeSocket())
        sent: list = []

        async def send_msgs(msgs: list) -> None:
            sent.extend(msgs)

        ctx.send_msgs = send_msgs

        async def server_loop() -> None:
            # mirrors a client's server_auth: ask for the password and/or slot name, then connect
            if prompt == "password":
                await ctx.server_auth(True)
            await ctx.get_username()
            if ctx.auth:
                await ctx.send_connect()

        ctx.server_task = asyncio.create_task(server_loop())
        await asyncio.sleep(0)  # let the loop reach the input prompt
        self.assertEqual(1, ctx.input_requests)

        await asyncio.wait_for(ctx.disconnect(), timeout=5)

        self.assertTrue(ctx.server_task.done())
        self.assertEqual(0, ctx.input_requests)
        self.assertFalse(sent, "No Connect should be sent after disconnecting before entering a name")
        return ctx

    async def test_disconnect_while_waiting_for_slot_name(self) -> None:
        ctx = await self._disconnect_while_prompted("slot")
        self.assertFalse(ctx.auth)

    async def test_disconnect_while_waiting_for_password(self) -> None:
        ctx = await self._disconnect_while_prompted("password")
        self.assertFalse(ctx.password)
