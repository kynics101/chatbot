"""Unit tests for commands.py (parser and validators). No device needed.

Tests marked @unittest.expectedFailure document KNOWN BUGS found by QA.
When the developer fixes a bug, the test will start "passing unexpectedly":
remove the decorator at that point so it becomes a normal regression test.
"""
import unittest

from commands import parse_command, validate_hostname, validate_interface


class TestParseValid(unittest.TestCase):
    def test_help(self):
        self.assertEqual(parse_command("/help"), {"action": "help"})

    def test_help_case_and_whitespace(self):
        self.assertEqual(parse_command("  /HELP  "), {"action": "help"})

    def test_desc_extracts_interface_and_text(self):  # T1
        r = parse_command("/desc GigabitEthernet1 Uplink to core")
        self.assertEqual(r, {"action": "desc",
                             "interface": "GigabitEthernet1",
                             "description": "Uplink to core"})

    def test_shutdown_enable_show(self):
        for cmd in ("shutdown", "enable", "show"):
            r = parse_command(f"/{cmd} GigabitEthernet2")
            self.assertEqual(r, {"action": cmd, "interface": "GigabitEthernet2"})

    def test_hostname(self):
        self.assertEqual(parse_command("/hostname Router-1"),
                         {"action": "hostname", "hostname": "Router-1"})


class TestParseInvalid(unittest.TestCase):  # T2
    def assert_rejected(self, text):
        with self.assertRaises(ValueError):
            parse_command(text)

    def test_empty_and_blank(self):
        for t in ("", "   ", None):
            self.assert_rejected(t)

    def test_unknown_command(self):
        self.assert_rejected("/reboot")
        self.assert_rejected("hello")

    def test_missing_arguments(self):
        for t in ("/desc", "/desc GigabitEthernet1", "/shutdown", "/enable",
                  "/show", "/hostname"):
            self.assert_rejected(t)

    def test_extra_arguments(self):
        for t in ("/help me", "/shutdown GigabitEthernet1 now",
                  "/hostname R1 extra"):
            self.assert_rejected(t)

    def test_description_length_boundary(self):
        parse_command("/desc GigabitEthernet1 " + "x" * 80)       # ok
        self.assert_rejected("/desc GigabitEthernet1 " + "x" * 81)  # too long

    def test_bad_interface_names(self):
        for name in ("Serial0", "Gi", "1", "Gi1;reboot", "Gi1.100",
                     "GigabitEthernet1/2/3/4", "../etc"):
            with self.assertRaises(ValueError, msg=name):
                validate_interface(name)

    def test_good_interface_names(self):
        for name in ("GigabitEthernet1", "GigabitEthernet0/0/1",
                     "Loopback0", "TenGigabitEthernet1/0/1"):
            self.assertEqual(validate_interface(name), name)

    def test_hostname_boundaries(self):
        validate_hostname("a" * 63)
        for bad in ("a" * 64, "1router", "-router", "my router", "r_1", ""):
            with self.assertRaises(ValueError, msg=bad):
                validate_hostname(bad)


class TestSpecialCharacters(unittest.TestCase):
    def test_xml_special_chars_pass_parser_unchanged(self):
        # Parser must not mangle the text; escaping is netconf_ops' job.
        r = parse_command("/desc GigabitEthernet1 a<b&c>")
        self.assertEqual(r["description"], "a<b&c>")


class TestKnownBugs(unittest.TestCase):
    @unittest.expectedFailure
    def test_BUG_hostname_must_not_end_with_hyphen(self):
        with self.assertRaises(ValueError):
            validate_hostname("R1-")

    @unittest.expectedFailure
    def test_BUG_description_must_be_single_line(self):
        with self.assertRaises(ValueError):
            parse_command("/desc GigabitEthernet1 line1\nline2")

    @unittest.expectedFailure
    def test_BUG_abbreviation_is_normalised_to_full_name(self):
        # NETCONF ietf-interfaces expects the full name, so "Gi1" or
        # "gigabitethernet1" would not match on the device.
        r = parse_command("/show Gi1")
        self.assertEqual(r["interface"], "GigabitEthernet1")

    @unittest.expectedFailure
    def test_BUG_interface_name_case_is_normalised(self):
        r = parse_command("/show gigabitethernet1")
        self.assertEqual(r["interface"], "GigabitEthernet1")


if __name__ == "__main__":
    unittest.main()
