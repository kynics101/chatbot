# connects commands.py and netconf and calls which netconf function to execute
import xml.etree.ElementTree as ET

from commands import parse_command
from netconf_ops import (
    get_interface_config,
    configure_interface_description,
    configure_interface_state,
    configure_hostname
)


def format_interface(xml_text):
    """Turn the NETCONF interface XML into a short, readable summary."""

    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return xml_text

    def find(parent, tag):
        for element in parent.iter():
            if element.tag.split("}")[-1] == tag:
                return element
        return None

    interface = find(root, "interface")

    if interface is None:
        return "Interface not found on the device."

    def text_of(tag):
        element = find(interface, tag)
        return (element.text or "").strip() if element is not None else ""

    enabled = text_of("enabled").lower()
    status = "enabled" if enabled == "true" else "shut down"
    ip = text_of("ip")
    netmask = text_of("netmask")

    return (
        f"Interface: {text_of('name')}\n"
        f"Status: {status}\n"
        f"Description: {text_of('description') or '(none)'}\n"
        f"IPv4: {f'{ip} {netmask}'.strip() if ip else '(none)'}"
    )


def execute_command(message):
    """Parse a command and execute the corresponding operation."""

    command = parse_command(message)
    action = command["action"]

    if action == "help":
        return (
            "Available NetBot-L1 commands:\n"
            "/desc <interface> <description> - Set interface description\n"
            "/shutdown <interface> - Shut down an interface\n"
            "/enable <interface> - Enable an interface\n"
            "/hostname <name> - Change router hostname\n"
            "/show <interface> - Display interface configuration\n"
            "/help - Display available commands"
        )

    if action == "show":
        return format_interface(get_interface_config(command["interface"]))

    if action == "desc":
        result = configure_interface_description(
            command["interface"],
            command["description"]
        )
        return (
            f"Description of {command['interface']} updated and verified:\n"
            f"{command['description']}"
        )

    if action == "shutdown":
        result = configure_interface_state(
            command["interface"], False
        )
        return f"{command['interface']} shut down and verified."

    if action == "enable":
        result = configure_interface_state(
            command["interface"], True
        )
        return f"{command['interface']} enabled and verified."

    if action == "hostname":
        result = configure_hostname(command["hostname"])
        return f"Router hostname changed to {command['hostname']} and verified."

    raise ValueError("Unsupported command.")
