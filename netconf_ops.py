

from xml.sax.saxutils import escape
import os
from dotenv import load_dotenv
from ncclient import manager

load_dotenv(override=True)

DEVICE_HOST = os.getenv("DEVICE_HOST")
DEVICE_PORT = int(os.getenv("DEVICE_PORT", 830))
DEVICE_USERNAME = os.getenv("DEVICE_USERNAME")
DEVICE_PASSWORD = os.getenv("DEVICE_PASSWORD")

print("NETCONF target:", DEVICE_HOST)
print("NETCONF port:", DEVICE_PORT)


def get_interface_config(interface):
    """Retrieve the running configuration of a specific interface."""

    if not all([DEVICE_HOST, DEVICE_USERNAME, DEVICE_PASSWORD]):
        raise ValueError("Missing router credentials in .env")

    filter_xml = f"""
    <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
        <interface>
            <name>{interface}</name>
        </interface>
    </interfaces>
    """

    with manager.connect(
        host=DEVICE_HOST,
        port=DEVICE_PORT,
        username=DEVICE_USERNAME,
        password=DEVICE_PASSWORD,
        hostkey_verify=False,
        device_params={"name": "iosxe"},
        timeout=30,
        allow_agent=False,
        look_for_keys=False
    ) as connection:

        result = connection.get_config(
            source="running",
            filter=("subtree", filter_xml)
        )

        return result.data_xml

#/description

def configure_interface_description(interface, description):
    """Update an interface description through NETCONF."""

    if not all([DEVICE_HOST, DEVICE_USERNAME, DEVICE_PASSWORD]):
        raise ValueError("Missing router credentials in .env")

    config_xml = f"""
    <config>
        <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
            <interface>
                <name>{interface}</name>
                <description>{description}</description>
            </interface>
        </interfaces>
    </config>
    """

    with manager.connect(
        host=DEVICE_HOST,
        port=DEVICE_PORT,
        username=DEVICE_USERNAME,
        password=DEVICE_PASSWORD,
        hostkey_verify=False,
        device_params={"name": "iosxe"},
        timeout=30,
        allow_agent=False,
        look_for_keys=False
    ) as connection:

        result = connection.edit_config(
            target="running",
            config=config_xml
        )

        return result

def configure_interface_description(interface, description):
    """Update and verify an interface description through NETCONF."""

    if not all([DEVICE_HOST, DEVICE_USERNAME, DEVICE_PASSWORD]):
        raise ValueError("Missing router credentials in .env")

    interface_xml = escape(interface)
    description_xml = escape(description)

    config_xml = f"""
    <config>
        <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
            <interface>
                <name>{interface_xml}</name>
                <description>{description_xml}</description>
            </interface>
        </interfaces>
    </config>
    """

    # Retrieve configuration before the change
    before = get_interface_config(interface)

    with manager.connect(
        host=DEVICE_HOST,
        port=DEVICE_PORT,
        username=DEVICE_USERNAME,
        password=DEVICE_PASSWORD,
        hostkey_verify=False,
        device_params={"name": "iosxe"},
        timeout=30,
        allow_agent=False,
        look_for_keys=False
    ) as connection:

        connection.edit_config(
            target="running",
            config=config_xml
        )

    # Retrieve configuration after the change
    after = get_interface_config(interface)

    if f"<description>{description_xml}</description>" not in after:
        raise RuntimeError("Configuration change could not be verified.")

    return {
        "before": before,
        "after": after,
        "verified": True
    }

#/enable and /shutdown

def configure_interface_state(interface, enabled):
    """Enable or shut down an interface through NETCONF and verify the change."""

    if not all([DEVICE_HOST, DEVICE_USERNAME, DEVICE_PASSWORD]):
        raise ValueError("Missing router credentials in .env")

    interface_xml = escape(interface)
    state = "true" if enabled else "false"

    # Retrieve configuration before the change
    before = get_interface_config(interface)

    config_xml = f"""
    <config>
        <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
            <interface>
                <name>{interface_xml}</name>
                <enabled>{state}</enabled>
            </interface>
        </interfaces>
    </config>
    """

    with manager.connect(
        host=DEVICE_HOST,
        port=DEVICE_PORT,
        username=DEVICE_USERNAME,
        password=DEVICE_PASSWORD,
        hostkey_verify=False,
        device_params={"name": "iosxe"},
        timeout=30,
        allow_agent=False,
        look_for_keys=False
    ) as connection:

        connection.edit_config(
            target="running",
            config=config_xml
        )

    # Retrieve configuration after the change
    after = get_interface_config(interface)

    import xml.etree.ElementTree as ET

    root = ET.fromstring(after)
    actual_state = None

    for element in root.iter():
        if element.tag.split("}")[-1] == "enabled":
            actual_state = element.text
            break

    if actual_state is None or actual_state.lower() != state:
        raise RuntimeError("Interface state change could not be verified.")

    return {
        "before": before,
        "after": after,
        "verified": True,
        "enabled": enabled
    }

#/hostname -- to change the router's name


def configure_hostname(hostname):
    """Change and verify the router hostname through NETCONF."""

    if not all([DEVICE_HOST, DEVICE_USERNAME, DEVICE_PASSWORD]):
        raise ValueError("Missing router credentials in .env")

    hostname_xml = escape(hostname)

    # Retrieve configuration before the change
    with manager.connect(
        host=DEVICE_HOST,
        port=DEVICE_PORT,
        username=DEVICE_USERNAME,
        password=DEVICE_PASSWORD,
        hostkey_verify=False,
        device_params={"name": "iosxe"},
        timeout=30,
        allow_agent=False,
        look_for_keys=False
    ) as connection:

        before = connection.get_config(source="running").data_xml

        config_xml = f"""
        <config>
            <native xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-native">
                <hostname>{hostname_xml}</hostname>
            </native>
        </config>
        """

        connection.edit_config(
            target="running",
            config=config_xml
        )

        # Retrieve configuration after the change
        after = connection.get_config(source="running").data_xml

    import xml.etree.ElementTree as ET

    root = ET.fromstring(after)
    actual_hostname = None

    for element in root.iter():
        if element.tag.split("}")[-1] == "hostname":
            actual_hostname = element.text
            break

    if actual_hostname != hostname:
        raise RuntimeError("Hostname change could not be verified.")

    return {
        "before": before,
        "after": after,
        "verified": True,
        "hostname": actual_hostname
    }


if __name__ == "__main__":
    print("NetBot-L1 - Interface Configuration Check")

    interface = input("Enter interface (e.g., GigabitEthernet1): ").strip()

    try:
        config = get_interface_config(interface)

        print("\nInterface configuration retrieved:")
        print(config)

    except Exception as error:
        print(f"\nFailed to retrieve interface configuration: {error}")