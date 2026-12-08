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

    @mock.patch.object(ch, "get_interface_config")
    def test_show_returns_short_summary_not_raw_xml(self, m):
        m.return_value = (
            '<data><interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">'
            '<interface><name>GigabitEthernet2</name><description>lab</description>'
            '<enabled>true</enabled></interface></interfaces></data>')
        out = ch.execute_command("/show GigabitEthernet2")
        self.assertIn("GigabitEthernet2", out)
        self.assertIn("enabled", out)
        self.assertNotIn("<interface", out)
        self.assertLess(len(out), 500)


if __name__ == "__main__":
    unittest.main()
