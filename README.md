# chatbot
NetBot-L1

A Webex Teams chatbot that lets L1 support engineers make small network changes by typing a command in a Webex room. The bot applies the change to a Cisco IOS XE device through NETCONF, checks the result, and confirms it in the same room.

Features
Change an interface description
Shut down or enable an interface
Change the device hostname
Show an interface's configuration (read-only)
Verifies every change by comparing the config before and after
Only approved Webex users can run configuration commands
Rejects invalid input (bad interface names, empty descriptions, invalid hostnames)
Commands
Command	What it does
/desc <interface> <text>	Set the interface description
/shutdown <interface>	Set the interface down
/enable <interface>	Set the interface up
/hostname <name>	Change the device hostname
/show <interface>	Show the interface configuration
/help	List available commands

Example:

/desc GigabitEthernet1 Uplink to core switch
How to use it
Install the requirements:
bash
pip install -r requirements.txt
Set your environment variables (names may differ in config.py):
bash
export WEBEX_BOT_TOKEN="your-bot-token"
export DEVICE_HOST="device-ip"
export DEVICE_USERNAME="username"
export DEVICE_PASSWORD="password"
Make sure NETCONF is enabled on the device (netconf-yang).
Start the bot:
bash
python bot.py
Add the bot to a Webex room and type /help.
