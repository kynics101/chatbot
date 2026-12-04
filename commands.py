#parse commands, valdiates inputs, and checks approved users


import re

# checks interface name format
def validate_interface(interface):
    """Check whether the interface name follows an accepted IOS XE format."""
    pattern = (
        r"^(GigabitEthernet|FastEthernet|TenGigabitEthernet|"
        r"Ethernet|Loopback|Gi|Fa|Te|Eth|Lo)"
        r"\d+(?:/\d+){0,2}$"
    )

    if not re.fullmatch(pattern, interface, re.IGNORECASE):
        raise ValueError("Invalid interface name.")

    return interface

#checks hostname format
def validate_hostname(hostname):
    """Validate a Cisco IOS XE hostname."""
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]{0,62}", hostname):
        raise ValueError(
            "Invalid hostname. Use 1-63 characters, "
            "beginning with a letter and containing only letters, "
            "numbers, or hyphens."
        )

    return hostname

# identifyy the command and extract argues
def parse_command(message):
    """Parse and validate a NetBot-L1 command."""

    if not message or not message.strip():
        raise ValueError("Command cannot be empty.")

    parts = message.strip().split(maxsplit=2)
    command = parts[0].lower()

    if command == "/help":
        if len(parts) != 1:
            raise ValueError("Usage: /help")

        return {"action": "help"}

    if command == "/desc":
        if len(parts) < 3:
            raise ValueError("Usage: /desc <interface> <description>")

        interface = validate_interface(parts[1])
        description = parts[2].strip()

        if not description:
            raise ValueError("Description cannot be empty.")

        if len(description) > 80:
            raise ValueError("Description must not exceed 80 characters.")

        return {
            "action": "desc",
            "interface": interface,
            "description": description
        }

    if command in ["/shutdown", "/enable", "/show"]:
        if len(parts) != 2:
            raise ValueError(f"Usage: {command} <interface>")

        interface = validate_interface(parts[1])

        return {
            "action": command[1:],
            "interface": interface
        }

    if command == "/hostname":
        if len(parts) != 2:
            raise ValueError("Usage: /hostname <name>")

        hostname = validate_hostname(parts[1])

        return {
            "action": "hostname",
            "hostname": hostname
        }

    raise ValueError(
        "Unknown command. Type /help to see available commands."
    )

#powershell testing
if __name__ == "__main__":
    print("NetBot-L1 Command Parser")
    print("Type /help to see commands. Type exit to quit.")

    while True:
        user_input = input("\nNetBot-L1> ")

        if user_input.lower() == "exit":
            break

        try:
            result = parse_command(user_input)
            print("Valid command:", result)

        except ValueError as error:
            print("Error:", error)
