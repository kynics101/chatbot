# connects commands.py and netconf and calls which netconf function to execute
from commands import parse_command
from netconf_ops import (
    get_interface_config,
    configure_interface_description,
    configure_interface_state,
    configure_hostname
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
        return get_interface_config(command["interface"])

    if action == "desc":
        result = configure_interface_description(
            command["interface"],
            command["description"]
        )
        return "Interface description updated and verified."

    if action == "shutdown":
        result = configure_interface_state(
            command["interface"], False
        )
        return "Interface shut down and verified."

    if action == "enable":
        result = configure_interface_state(
            command["interface"], True
        )
        return "Interface enabled and verified."

    if action == "hostname":
        result = configure_hostname(command["hostname"])
        return "Router hostname updated and verified."

    raise ValueError("Unsupported command.")
