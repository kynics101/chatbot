# QA bug list: NetBot-L1

Each item below is one GitHub Issue. Create it with **Issues > New issue**,
paste the title and body, and add the label shown. Test names refer to the
files in `tests/`. Each bug has a test marked `@unittest.expectedFailure`.
When the bug is fixed, remove that decorator so the test becomes a normal
regression test.

---

## 1. Management interface can be shut down
**Labels:** bug, high
**Assigned to:** Juliana

**What happens:** `/shutdown GigabitEthernet1` is accepted and passed to NETCONF.
**Expected:** The bot refuses to shut down the interface that NETCONF connects through, and replies with a clear message. Nothing is sent to the device.
**Why it matters:** Shutting it down cuts the bot off from the device. On a sandbox it can also lock everyone out.
**Test:** `tests/test_command_handler.py::test_BUG_management_interface_cannot_be_shut_down`

## 2. Approved-user list is not enforced
**Labels:** bug, high
**Assigned to:** Juliana

**What happens:** `config.ALLOWED_USERS` exists but nothing checks it. `execute_command()` has no sender argument, so any user in the room can change the device.
**Expected:** Commands from a user not in `ALLOWED_USERS` are refused with a polite message. The report (section 4.2) and test T3 both depend on this.
**Test:** `tests/test_command_handler.py::test_BUG_unauthorised_user_is_refused`

## 3. config.validate() crashes with NameError
**Labels:** bug, high
**Assigned to:** Juliana

**What happens:** `config.validate()` raises `NameError: name 'DEVICE_PASSWORD' is not defined`. The variable is named `DEVICE_PASS`.
**Expected:** `validate()` returns normally when all variables are set and lists the missing ones otherwise.
**Test:** `tests/test_config.py::test_BUG_validate_passes_when_all_vars_set`

## 4. config.py and netconf_ops.py use different settings
**Labels:** bug, medium
**Assigned to:** Juliana

**What happens:** `config.py` reads `DEVICE_USER` but `.env` defines `DEVICE_USERNAME`. `netconf_ops.py` ignores `config.py` and loads `.env` by itself.
**Expected:** One place loads the settings, with one set of names used everywhere.
**Test:** `tests/test_config.py::test_BUG_username_variable_matches_dotenv_name`

## 5. /show returns raw XML that is too long for Webex
**Labels:** bug, medium
**Assigned to:** Juliana

**What happens:** `/show` returns the full XML from the device (about 20,000 characters in a mocked example). Webex rejects long messages (about 7,000 characters).
**Expected:** The bot sends a short summary (name, description, enabled state) or truncates the text.
**Test:** `tests/test_command_handler.py::test_BUG_show_output_fits_in_a_webex_message`

## 6. Interface abbreviations and wrong case are accepted but not converted
**Labels:** bug, medium
**Assigned to:** Juliana

**What happens:** `Gi1` and `gigabitethernet1` pass validation, but they are sent to the device as typed. The device expects the full name `GigabitEthernet1`, so the change fails there.
**Expected:** Normalise to the full, correctly capitalised name before sending, or reject abbreviations.
**Tests:** `tests/test_commands.py::test_BUG_abbreviation_is_normalised_to_full_name` and `test_BUG_interface_name_case_is_normalised`

## 7. Hostname change reads the whole running-config
**Labels:** bug, medium
**Assigned to:** Juliana

**What happens:** `configure_hostname()` calls `get_config` with no filter and uses the first `<hostname>` element it finds. This is slow and could match an unrelated element.
**Expected:** Use a subtree filter on `native/hostname`, the same way `get_interface_config` filters by interface.
**Test:** `tests/test_netconf_ops.py::test_BUG_hostname_read_uses_a_filter`

## 8. Duplicate function definition in netconf_ops.py
**Labels:** bug, low
**Assigned to:** Juliana

**What happens:** `configure_interface_description` is defined twice. The first copy is dead code and does not escape its input.
**Expected:** Keep only the second (verified) version.
**Test:** `tests/test_netconf_ops.py::test_BUG_duplicate_function_definitions`

## 9. get_interface_config does not escape the interface name
**Labels:** bug, low
**Assigned to:** Juliana

**What happens:** The interface name is placed into XML unescaped. The parser blocks bad names today, but the function is unsafe if called directly.
**Expected:** Escape the name, as the other functions do.
**Test:** `tests/test_netconf_ops.py::test_BUG_get_interface_config_escapes_name`

## 10. Hostnames ending in a hyphen are accepted
**Labels:** bug, low
**Assigned to:** Juliana

**What happens:** `/hostname R1-` passes validation.
**Expected:** Rejected. A hostname must not end with a hyphen.
**Test:** `tests/test_commands.py::test_BUG_hostname_must_not_end_with_hyphen`

## 11. Descriptions containing a newline are accepted
**Labels:** bug, low
**Assigned to:** Juliana

**What happens:** A multi-line Webex message produces a description that contains a line break.
**Expected:** Reject it, or collapse it to one line.
**Test:** `tests/test_commands.py::test_BUG_description_must_be_single_line`

## 12. Housekeeping: import-time prints, unused variable, style warnings
**Labels:** bug, low
**Assigned to:** Juliana

**What happens:** `netconf_ops.py` prints the device host and port when it is imported. `command_handler.py` has an unused `result` variable (flake8 F841). flake8 reports about 20 style warnings.
**Expected:** No prints at import, no unused variables, and a clean flake8 run.
