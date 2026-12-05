"""Unit tests for command_handler.py with netconf_ops mocked."""
import unittest
from unittest import mock

import command_handler as ch


class TestHandler(unittest.TestCase):
    def test_help_lists_all_commands(self):
        out = ch.execute_command("/help")
        for cmd in ("/desc", "/shutdown", "/enable", "/hostname", "/show", "/help"):
            self.assertIn(cmd, out)

    def test_invalid_command_raises_valueerror(self):
        with self.assertRaises(ValueError):
            ch.execute_command("/bogus")

    @mock.patch.object(ch, "configure_interface_description")
    def test_desc_calls_netconf_with_parsed_args(self, m):
        m.return_value = {"verified": True}
        ch.execute_command("/desc GigabitEthernet2 Link to SW1")
        m.assert_called_once_with("GigabitEthernet2", "Link to SW1")

    @mock.patch.object(ch, "configure_interface_state")
    def test_shutdown_and_enable_flags(self, m):
        ch.execute_command("/shutdown GigabitEthernet2")
        m.assert_called_with("GigabitEthernet2", False)
        ch.execute_command("/enable GigabitEthernet2")
        m.assert_called_with("GigabitEthernet2", True)

    @mock.patch.object(ch, "configure_hostname")
    def test_hostname(self, m):
        ch.execute_command("/hostname Lab-R1")
        m.assert_called_once_with("Lab-R1")

    @mock.patch.object(ch, "configure_interface_description",
                       side_effect=RuntimeError("could not be verified"))
    def test_netconf_error_propagates(self, _):
        with self.assertRaises(RuntimeError):
            ch.execute_command("/desc GigabitEthernet2 x")

    @mock.patch.object(ch, "configure_interface_state")
    def test_no_netconf_call_on_invalid_input(self, m):
        with self.assertRaises(ValueError):
            ch.execute_command("/shutdown Serial9")
        m.assert_not_called()


class TestKnownBugs(unittest.TestCase):
    @unittest.expectedFailure
    @mock.patch.object(ch, "configure_interface_state")
    def test_BUG_management_interface_cannot_be_shut_down(self, m):
        # Shutting the interface NETCONF runs over cuts the bot off.
        with self.assertRaises(ValueError):
            ch.execute_command("/shutdown GigabitEthernet1")
        m.assert_not_called()

    @unittest.expectedFailure
    @mock.patch.object(ch, "get_interface_config", return_value="<x/>" * 5000)
    def test_BUG_show_output_fits_in_a_webex_message(self, _):
        # Webex rejects very long messages (~7,000 characters).
        self.assertLess(len(ch.execute_command("/show GigabitEthernet2")), 7000)

    @unittest.expectedFailure
    def test_BUG_unauthorised_user_is_refused(self):
        # execute_command takes no user argument, so the allow-list that the
        # report describes cannot be enforced here.
        with self.assertRaises(PermissionError):
            ch.execute_command("/help", sender="stranger@example.com")


if __name__ == "__main__":
    unittest.main()
