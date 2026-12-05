"""Unit tests for netconf_ops.py with a mocked ncclient session (T4-T6)."""
import unittest
from unittest import mock

import netconf_ops

NS = 'xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"'


def reply(xml):
    return mock.Mock(data_xml=xml)


def iface_xml(desc=None, enabled=None):
    body = "<name>GigabitEthernet1</name>"
    if desc is not None:
        body += f"<description>{desc}</description>"
    if enabled is not None:
        body += f"<enabled>{enabled}</enabled>"
    return f'<data><interfaces {NS}><interface>{body}</interface></interfaces></data>'


def host_xml(name):
    return ('<data><native xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-native">'
            f'<hostname>{name}</hostname></native></data>')


class NetconfBase(unittest.TestCase):
    def setUp(self):
        p = mock.patch.multiple(netconf_ops, DEVICE_HOST="1.2.3.4",
                                DEVICE_USERNAME="u", DEVICE_PASSWORD="p",
                                DEVICE_PORT=830)
        p.start()
        self.addCleanup(p.stop)
        c = mock.patch.object(netconf_ops.manager, "connect")
        self.connect = c.start()
        self.addCleanup(c.stop)
        self.conn = self.connect.return_value.__enter__.return_value

    def sent_config(self):
        return self.conn.edit_config.call_args.kwargs["config"]


class TestDescription(NetconfBase):
    def test_success_returns_before_after_verified(self):  # T5
        self.conn.get_config.side_effect = [reply(iface_xml("old")),
                                            reply(iface_xml("new"))]
        r = netconf_ops.configure_interface_description("GigabitEthernet1", "new")
        self.assertTrue(r["verified"])
        self.assertIn("old", r["before"])
        self.assertIn("new", r["after"])
        self.assertIn("<description>new</description>", self.sent_config())

    def test_xml_special_characters_are_escaped(self):  # T4
        self.conn.get_config.side_effect = [reply(iface_xml("")),
                                            reply(iface_xml("a&lt;b&amp;c"))]
        netconf_ops.configure_interface_description("GigabitEthernet1", "a<b&c")
        sent = self.sent_config()
        self.assertIn("a&lt;b&amp;c", sent)
        self.assertNotIn("a<b&c", sent)

    def test_unverified_change_raises(self):
        self.conn.get_config.side_effect = [reply(iface_xml("old")),
                                            reply(iface_xml("old"))]
        with self.assertRaises(RuntimeError):
            netconf_ops.configure_interface_description("GigabitEthernet1", "new")

    def test_connection_failure_propagates_cleanly(self):  # T6
        self.connect.side_effect = OSError("unreachable")
        with self.assertRaises(OSError):
            netconf_ops.configure_interface_description("GigabitEthernet1", "x")
        self.conn.edit_config.assert_not_called()

    def test_missing_credentials_raise_before_connecting(self):
        with mock.patch.object(netconf_ops, "DEVICE_PASSWORD", None):
            with self.assertRaises(ValueError):
                netconf_ops.configure_interface_description("GigabitEthernet1", "x")
        self.connect.assert_not_called()


class TestState(NetconfBase):
    def test_shutdown_verified(self):
        self.conn.get_config.side_effect = [reply(iface_xml(enabled="true")),
                                            reply(iface_xml(enabled="false"))]
        r = netconf_ops.configure_interface_state("GigabitEthernet1", False)
        self.assertTrue(r["verified"])
        self.assertIn("<enabled>false</enabled>", self.sent_config())

    def test_enable_verified(self):
        self.conn.get_config.side_effect = [reply(iface_xml(enabled="false")),
                                            reply(iface_xml(enabled="true"))]
        r = netconf_ops.configure_interface_state("GigabitEthernet1", True)
        self.assertTrue(r["enabled"])

    def test_state_not_changed_raises(self):
        self.conn.get_config.side_effect = [reply(iface_xml(enabled="true")),
                                            reply(iface_xml(enabled="true"))]
        with self.assertRaises(RuntimeError):
            netconf_ops.configure_interface_state("GigabitEthernet1", False)

    def test_enabled_leaf_missing_raises(self):
        self.conn.get_config.side_effect = [reply(iface_xml()), reply(iface_xml())]
        with self.assertRaises(RuntimeError):
            netconf_ops.configure_interface_state("GigabitEthernet1", True)


class TestHostname(NetconfBase):
    def test_hostname_verified(self):
        self.conn.get_config.side_effect = [reply(host_xml("old")),
                                            reply(host_xml("NewName"))]
        r = netconf_ops.configure_hostname("NewName")
        self.assertEqual(r["hostname"], "NewName")
        self.assertIn("<hostname>NewName</hostname>", self.sent_config())

    def test_hostname_not_changed_raises(self):
        self.conn.get_config.side_effect = [reply(host_xml("old")),
                                            reply(host_xml("old"))]
        with self.assertRaises(RuntimeError):
            netconf_ops.configure_hostname("NewName")


class TestKnownBugs(NetconfBase):
    @unittest.expectedFailure
    def test_BUG_hostname_read_uses_a_filter(self):
        # get-config of the WHOLE running-config is slow and can match an
        # unrelated <hostname> element. It should use a subtree filter.
        self.conn.get_config.side_effect = [reply(host_xml("old")),
                                            reply(host_xml("NewName"))]
        netconf_ops.configure_hostname("NewName")
        for call in self.conn.get_config.call_args_list:
            self.assertIn("filter", call.kwargs)

    @unittest.expectedFailure
    def test_BUG_get_interface_config_escapes_name(self):
        self.conn.get_config.return_value = reply(iface_xml())
        netconf_ops.get_interface_config("Gi1<x>")
        flt = self.conn.get_config.call_args.kwargs["filter"][1]
        self.assertNotIn("<x>", flt)

    @unittest.expectedFailure
    def test_BUG_duplicate_function_definitions(self):
        import inspect
        src = inspect.getsource(netconf_ops)
        self.assertEqual(src.count("def configure_interface_description"), 1)


if __name__ == "__main__":
    unittest.main()
