# QA bug list: NetBot-L1

Updated 8 December 2026 after Juliana's `bot.py`, `config.py` and
`netconf_ops.py` changes. Each item below is one GitHub Issue. Create it with
**Issues > New issue**, paste the title and body, and add the label shown.
Test names refer to the files in `tests/`. Each open bug has a test marked
`@unittest.expectedFailure`. When the bug is fixed, pytest reports that test as
an unexpected success. Remove the decorator and the `BUG` in the name so it
becomes a normal regression test.

## Fixed since the first version of this list

- `config.validate()` crashed with a NameError.
- `.env` used `DEVICE_USERNAME` but `config.py` read `DEVICE_USER`.
- `configure_interface_description` was defined twice.
- `/show` returned raw XML. It now returns a short summary.
- The approved-user list is now enforced in `bot.py`
  (covered by `tests/test_bot.py`).
- `netconf_ops.py` no longer prints at import.

---

## 1. Management interface can be shut down

**Labels:** bug, high
**Assigned to:** Juliana

**What happens:** `/shutdown GigabitEthernet1` is accepted and passed to NETCONF.
**Expected:** The bot refuses to shut down the interface that NETCONF connects through, and replies with a clear message. Nothing is sent to the device.
**Why it matters:** Shutting it down cuts the bot off from the device. On a sandbox it can also lock everyone out.
**Test:** `tests/test_command_handler.py::test_BUG_management_interface_cannot_be_shut_down`

## 2. Interface abbreviations and wrong case are accepted but not converted

**Labels:** bug, medium
**Assigned to:** Juliana

**What happens:** `Gi1` and `gigabitethernet1` pass validation, but they are sent to the device as typed. The device expects the full name `GigabitEthernet1`, so the change is likely to fail there.
**Expected:** Normalise to the full, correctly capitalised name before sending, or reject abbreviations.
**Tests:** `tests/test_commands.py::test_BUG_abbreviation_is_normalised_to_full_name` and `test_BUG_interface_name_case_is_normalised`

## 3. Hostname change reads the whole running-config

**Labels:** bug, medium
**Assigned to:** Juliana

**What happens:** `configure_hostname()` calls `get_config` with no filter and uses the first `<hostname>` element it finds. This is slow and could match an unrelated element.
**Expected:** Use a subtree filter on `native/hostname`, the same way `get_interface_config` filters by interface.
**Test:** `tests/test_netconf_ops.py::test_BUG_hostname_read_uses_a_filter`

## 4. get_interface_config does not escape the interface name

**Labels:** bug, low
**Assigned to:** Juliana

**What happens:** The interface name is placed into XML unescaped. The parser blocks bad names today, but the function is unsafe if called directly.
**Expected:** Escape the name, as the other functions do.
**Test:** `tests/test_netconf_ops.py::test_BUG_get_interface_config_escapes_name`

## 5. Hostnames ending in a hyphen are accepted

**Labels:** bug, low
**Assigned to:** Juliana

**What happens:** `/hostname R1-` passes validation.
**Expected:** Rejected. A hostname must not end with a hyphen.
**Test:** `tests/test_commands.py::test_BUG_hostname_must_not_end_with_hyphen`

## 6. Descriptions containing a newline are accepted

**Labels:** bug, low
**Assigned to:** Juliana

**What happens:** A multi-line Webex message produces a description that contains a line break.
**Expected:** Reject it, or collapse it to one line.
**Test:** `tests/test_commands.py::test_BUG_description_must_be_single_line`

## 7. Housekeeping: unused code, style warnings, README

**Labels:** bug, low
**Assigned to:** Juliana (README: Kyleen)

**What happens:**
- flake8 reports an unused import in `netconf_ops.py` (`load_dotenv`, F401) and an unused variable in `command_handler.py` (`result`, F841).
- flake8 also reports a number of style warnings (comment format, blank lines, spacing in `config.py`, missing newline at end of file).
- `README.md` is still the original two-line stub. The report (section 4.3) says it explains setup, environment variables, commands and how to run the tests.

**Expected:** A clean flake8 run, and a README with setup steps, the `.env` variable names, the command list and `python -m pytest -q`.

## 8. Lab-only security shortcut to document

**Labels:** documentation, low
**Assigned to:** Kyleen

**What happens:** `netconf_ops.py` connects with `hostkey_verify=False`, so the router's SSH host key is not checked.
**Expected:** Acceptable for a lab, but it should be listed under Limitations in the report.
