# NetBot-L1

## Project Purpose

NetBot-L1 is a Webex Teams ChatOps bot that helps Level 1 (L1) support engineers make small, repetitive network changes without logging in to the device CLI. An engineer types a short command in a Webex room. The bot applies the change to a Cisco IOS XE device through NETCONF, verifies the result by comparing the configuration before and after, and confirms the outcome in the same room.

It supports changing an interface description, shutting down or enabling an interface, and changing the device hostname. Only approved Webex users can run configuration commands, and invalid input is rejected.

## Setup

**Prerequisites**

- Python 3.8 or newer
- A Cisco IOS XE device (lab or DevNet sandbox) with NETCONF enabled
- A Webex bot account and access token from [developer.webex.com](https://developer.webex.com)
- A public HTTPS URL for the Webex webhook (for example, an `ngrok` tunnel for lab testing)

**Steps**

1. Clone the repository and enter the folder:
   ```bash
   git clone https://github.com/<your-team>/netbot-l1.git
   cd netbot-l1
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Enable NETCONF on the device:
   ```
   conf t
    netconf-yang
   end
   ```
5. Set the environment variables (see the next section).
6. Expose the local port and register the Webex webhook to point at that URL:
   ```bash
   ngrok http 5000
   ```
7. Start the bot:
   ```bash
   python bot.py
   ```
8. Add the bot to a Webex room and send `/help`.

## Environment Variables

Secrets are never committed to the repository. Set these before starting the bot. The names below are examples; use the names defined in `config.py`.

| Variable | Description |
| --- | --- |
| `WEBEX_BOT_TOKEN` | Access token of the Webex bot |
| `DEVICE_HOST` | IP address or hostname of the IOS XE device |
| `DEVICE_USERNAME` | NETCONF username |
| `DEVICE_PASSWORD` | NETCONF password |
| `ALLOWED_USERS` | Comma-separated Webex emails allowed to run configuration commands |

```bash
export WEBEX_BOT_TOKEN="your-bot-token"
export DEVICE_HOST="192.0.2.10"
export DEVICE_USERNAME="admin"
export DEVICE_PASSWORD="your-password"
export ALLOWED_USERS="engineer1@example.com,engineer2@example.com"
```

## Commands

Type these in the Webex room where the bot is added.

| Command | What it does |
| --- | --- |
| `/desc <interface> <text>` | Set the interface description |
| `/shutdown <interface>` | Set the interface administratively down |
| `/enable <interface>` | Set the interface administratively up |
| `/hostname <name>` | Change the device hostname |
| `/show <interface>` | Show the interface configuration (read-only) |
| `/help` | List available commands |

Examples:

```
/desc GigabitEthernet1 Uplink to core switch
/shutdown GigabitEthernet2
/hostname LAB-R1
```

## How to Run the Tests

The tests use `unittest` with mocks for the NETCONF session and Webex calls, so no live device or internet connection is needed.

```bash
python -m unittest discover -s tests -v
```

The same command runs automatically in Jenkins on every GitHub commit.
