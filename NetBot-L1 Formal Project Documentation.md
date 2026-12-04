## NetBot-L1: A Webex Teams ChatOps Bot for NETCONF-Based L1 Support Provisioning

IT26210 – System Integration and Architecture (DEVASC) · Alternative Assessment: Formal Project Documentation

Group name: [Group name]

## Proponents and roles:

- [Member 1 name], Scrum Leader

- [Member 2 name], Lead Python Developer

- [Member 3 name], QA/Testing Engineer and Recorder

Instructor: [Instructor name]

Date submitted: [Date]

GitHub repository: [https://github.com/your-team/netbot-l1]

Video pitch: [unlisted YouTube/Vimeo link or file name]

## 1. Objectives => Andrea

Level 1 (L1) support engineers regularly receive small, repetitive change requests, such as relabelling an interface, bringing a port up or down, or correcting a hostname. Doing these by hand over a command line is slow and error-prone, and it forces junior staff to log in to production-style devices directly. This project solves that problem with a simple Webex Teams chatbot: the engineer types a short command in a Webex room, and the bot applies the change to the device through NETCONF, checks the result, and confirms it in the same room.

## General Objective

To develop a Python-based Webex Teams chatbot that lets L1 support engineers apply three specific running-config changes to a network device through NETCONF, verify the resulting configuration, and receive a confirmation message in the Webex room, while the team applies Agile (Scrum) practices, GitHub social coding, and a Jenkins CI/CD pipeline.

## Specific Objectives

- 1. To build a Webex Teams bot that receives commands from a room through a webhook and replies using the Webex REST API over HTTPS.

- 2. To implement NETCONF operations in Python (using ncclient) that apply three configuration changes: interface description, interface administrative state (up/down), and device hostname.

- 3. To verify every change by retrieving the running-config before and after the edit, comparing the two, and reporting the verified result back to the Webex room.

- 4. To write Python unit tests for the command parser and configuration logic, and to establish a Jenkins CI/CD pipeline that runs those tests automatically on every new GitHub commit.


- 5. To apply Scrum roles, sprint planning, and a GitHub branching, pull request, and code review workflow within a three-member team.

## 2. Scopes and Limitations => Jules

## Scope

The project covers the following:

- APIs and protocols: the Webex Teams (Webex) REST API for bots, webhooks, and messages over HTTPS, and NETCONF over SSH (port 830) using the ietf-interfaces and Cisco-IOS-XE-native YANG models.

- Target device: one Cisco IOS XE router in a lab or DevNet sandbox environment: [device model and address].

- User interface type: a command-driven chat interface inside a Webex Teams room (not a GUI). Python console logs are used for debugging.

- Supported commands: the three provisioning changes listed in the table below, plus help and read-only show commands.

- Verification: retrieval of the running-config with NETCONF get-config before and after each change, with a confirmation message posted to the room.

- Agile methodology: Scrum with [3] sprints of [1 week] each, a product backlog, sprint planning, daily check-ins, and sprint reviews and retrospectives.

- Version control and CI/CD: GitHub (feature branches, pull requests, code review) and a Jenkins pipeline triggered by GitHub webhooks to run Python unit tests.

| Command | Change applied through NETCONF | YANG model |
| --- | --- | --- |
| /desc <interface> | Set the interface description | ietf-interfaces |
| <text> |   |   |
| /shutdown <interface> | Set the interface administrative state | ietf-interfaces |
| and /enable <interface> |   |   |
| /hostname <name> | Change the device hostname | Cisco-IOS-XE-native |
| /show <interface> | Read-only: display the interface | ietf-interfaces |
|   | configuration |   |
| /help | List available commands | not applicable |

## Limitations

- The bot targets a single lab device type (Cisco IOS XE) and does not support multi-vendor environments.

- Only the three listed configuration changes are automated. Routing, ACL, VLAN, and other changes are not covered.

- The solution is designed for a lab environment. It lacks enterprise-grade security such as a secrets vault, full role-based access control, and TLS-terminated production hosting.


- The bot uses a simple allow-list of approved Webex users and does not integrate with a corporate identity provider.

- Webhook testing relies on a temporary public tunnel (for example, ngrok) because the lab machine has no permanent public address.

- Automatic rollback on failure is not included. Due to time constraints, it remains in the project backlog.

- Natural-language understanding is not included. The bot accepts only fixed command syntax.

## 3. Related Literatures

This section reviews the technologies, tools, and concepts that form the foundation of the project. Numbers in square brackets refer to the reference list at the end of this section.

## 3.1 Network Programmability and Software-Defined Networking =>Ky

Traditional network management depends on engineers typing commands into each device one at a time. Network programmability replaces this with software that configures and monitors devices through well-defined APIs and data models [1]. Software-Defined Networking (SDN) takes the idea further by separating the control plane from the data plane so the network can be managed centrally and programmatically [2]. Even where a full SDN controller is not used, the same principle applies: configuration becomes data that code can generate, validate, and compare. This project applies the principle at small scale, with a chatbot as the front end and NETCONF as the programmable interface to the device.

## 3.2 NETCONF and YANG => Andrea

NETCONF is an IETF protocol for installing, manipulating, and deleting the configuration of network devices [3]. It exchanges XML messages over a secure transport, most commonly SSH [4], and provides operations such as get-config, edit-config, and commit. Compared with screen-scraping a command line, NETCONF returns structured data, reports errors in a consistent format, and supports validation before a change is applied. YANG is the data modeling language that defines the structure of that configuration and state data [5]. Standard models such as ietf-interfaces define interface configuration in a vendor- neutral way [6], and common data types are defined in a shared YANG type library [7]. NETCONF also has an access control model that limits what each user can read or change [8], which supports the least- privilege approach recommended for any automation account. In Python, the ncclient library wraps NETCONF sessions and operations [9], which is why it was selected for this project.

## 3.3 REST APIs and the Webex Teams API => Jules

REST describes an architectural style in which resources are accessed with standard HTTP methods and exchanged in formats such as JSON [10]. The Webex for Developers platform exposes REST endpoints for sending and reading messages, and bots are special accounts that act on behalf of an application [11]. Webhooks allow Webex to notify the application when a new message arrives, so the bot does not have to poll continuously [11]. The bot's access token is a secret and must be protected, which is why this project loads it from environment variables rather than from the source code.


## 3.4 Cisco DevNet and the DEVASC Learning Path => ky

Cisco DevNet provides documentation, learning labs, and always-on and reservable sandboxes for practising programmability against real IOS XE devices [12]. The DevNet Associate course materials used in this class introduce the Python, REST, NETCONF, Git, and CI/CD skills that this project combines [13].

## 3.5 Agile and Scrum => Andrea

Scrum is an Agile framework that organizes work into short sprints with defined roles, events, and artifacts [14]. Its emphasis on a prioritized backlog, frequent inspection, and retrospectives suits small teams that must deliver working increments quickly. In this project the Scrum Leader facilitates the process, the Recorder captures decisions and test evidence, and the developer delivers the increments.

## 3.6 Version Control, Social Coding, and CI/CD => jules

Git supports distributed development through branching and merging [15], and GitHub adds pull requests, code review, and branch protection on top of Git [16]. Continuous Integration/Continuous Delivery (CI/CD) automates building and testing each change so that defects are found early. Jenkins is a widely used automation server that defines pipelines in a Jenkinsfile and can be triggered by GitHub webhooks [17]. Python's built-in unittest framework and its mock library make it possible to test code that talks to external systems without needing a live device on every run [18].

## References

- 1. J. Edelman, S. S. Lowe, and M. Oswalt, Network Programmability and Automation: Skills for the Next-Generation Network Engineer. Sebastopol, CA: O'Reilly Media, 2018.

- 2. D. Kreutz, F. M. V. Ramos, P. E. Veríssimo, C. E. Rothenberg, S. Azodolmolky, and S. Uhlig, "Software-Defined Networking: A Comprehensive Survey," Proceedings of the IEEE, vol. 103, no. 1, pp. 14–76, 2015.

- 3. R. Enns, M. Bjorklund, J. Schönwälder, and A. Bierman, "Network Configuration Protocol (NETCONF)," RFC 6241, IETF, June 2011.

- 4. M. Wasserman, "Using the NETCONF Protocol over Secure Shell (SSH)," RFC 6242, IETF, June 2011.

- 5. M. Bjorklund, "The YANG 1.1 Data Modeling Language," RFC 7950, IETF, August 2016.

- 6. M. Bjorklund, "A YANG Data Model for Interface Management," RFC 8343, IETF, March 2018.

- 7. J. Schönwälder, Ed., "Common YANG Data Types," RFC 6991, IETF, July 2013.

- 8. A. Bierman and M. Bjorklund, "Network Configuration Access Control Model," RFC 8341, IETF, March 2018.

- 9. ncclient Developers, "ncclient: Python library for NETCONF clients," documentation, ncclient.readthedocs.io.

- 10. R. T. Fielding, "Architectural Styles and the Design of Network-based Software Architectures," Ph.D. dissertation, University of California, Irvine, 2000.

- 11. Cisco, "Webex for Developers: Bots, Webhooks, and Messages API," developer.webex.com.

- 12. Cisco, "Cisco DevNet: IOS XE Programmability and DevNet Sandbox," developer.cisco.com.

- 13. Cisco Networking Academy, DevNet Associate (DEVASC) Course Materials, netacad.com.

- 14. K. Schwaber and J. Sutherland, The Scrum Guide, scrumguides.org, 2020.

- 15. S. Chacon and B. Straub, Pro Git, 2nd ed. New York, NY: Apress, 2014.


- 16. GitHub, "GitHub Docs: Pull Requests and Protected Branches," docs.github.com.

- 17. Jenkins Project, "Jenkins User Documentation: Pipeline," jenkins.io/doc.

- 18. Python Software Foundation, "unittest and unittest.mock," The Python Standard Library, docs.python.org.

## 4. Implementation

## 4.1 Team Dynamics and Agile Process => ky

The team has three members and applied Scrum in a reduced form that fits the team size.

| Member | Scrum role | Technical role Main responsibilities |   |
| --- | --- | --- | --- |
| [Member 1] | Scrum Leader | Project and | Facilitates sprint planning, daily check-ins, |
|   |   | integration | reviews, and retrospectives. Maintains the |
|   |   | lead | backlog and board. Removes blockers. |
|   |   |   | Manages the GitHub repository settings and |
|   |   |   | reviews pull requests. |
| [Member 2] Development Team |   | Lead Python | Implements the Webex bot, the webhook |
|   |   | Developer | handler, and the NETCONF functions. Opens |
|   |   |   | pull requests for each feature. |
| [Member 3] Development Team |   | QA/Testing | Writes unit tests and test cases, maintains |
|   |   | Engineer and | the Jenkins pipeline, records meeting |
|   |   | Recorder | minutes and decisions, and verifies each |
|   |   |   | increment against its acceptance criteria. |

Backlog and sprint planning. The product backlog was kept as a GitHub Projects Kanban board with the columns Backlog, Sprint Backlog, In Progress, In Review, and Done. Each item was written as a user story with acceptance criteria and was prioritized by the Scrum Leader. The planned sprints are summarized below. Update this table with the actual dates and outcomes.

| Sprint | Goal | Main backlog items | Outcome |
| --- | --- | --- | --- |
| Sprint 1 | Foundations | Create the GitHub repository, set up the Webex | [Outcome] |
|   |   | bot and webhook, establish the NETCONF |   |
|   |   | connection to the lab device, and run get-config |   |
| Sprint 2 | Core features | Implement the three config changes, the | [Outcome] |
|   |   | verification logic, and the Webex confirmation |   |
|   |   | messages, and write the first unit tests |   |
| Sprint 3 Quality and delivery |   | Set up the Jenkins pipeline, add error handling | [Outcome] |
|   |   | and the user allow-list, complete the |   |
|   |   | documentation, and record the video |   |

Communication and ceremonies. The team communicated in a Webex Teams space and met [number] times per week. Sprint planning took place at the start of each sprint, a short daily check-in covered


progress and blockers, and a review and retrospective closed each sprint. The Recorder stored the minutes in the repository's docs folder.

## 4.2 System Architecture and Design => jules

The system has five main parts. A support engineer sends a command in a Webex room. Webex delivers the message event to the bot's webhook endpoint. The bot's Python application validates and parses the command. The NETCONF module then connects to the device, reads the current running-config, applies the change with edit-config, and reads the running-config again. Finally, the bot posts the confirmation to the room through the Webex REST API. GitHub stores the code, and Jenkins tests every commit. Figure 1 shows how these parts interact.

Figure 1 · system architecture · 8 components

Figure 1. The bot applies each change through NETCONF and checks it with get-config before replying in Webex, while Jenkins tests the code on every GitHub commit.

## Application modules.

- bot.py: Flask webhook receiver, message retrieval, and reply functions.

- commands.py: command parsing, input validation (interface names, description length, hostname rules), and the user allow-list.

- netconf_ops.py: NETCONF connection, get-config, edit-config templates for the three changes, and the before/after comparison.

- config.py: loads the Webex token, device address, and credentials from environment variables.

- tests/: unit tests for the parser, validators, and NETCONF logic (with mocked device responses).

- Jenkinsfile: the CI pipeline definition.

Security design. The Webex token and the device credentials are never committed to GitHub. They are supplied as environment variables locally and as Jenkins credentials in the pipeline. Only approved Webex users can issue configuration commands, and all other users receive a polite refusal.


## 4.3 Development and Version Control => ky

The team used GitHub for social coding.

- Repository and access: the Scrum Leader created the repository and invited the other two members as collaborators. The README.md explains the project purpose, setup, environment variables, commands, and how to run the tests.

- Branching strategy: the main branch is protected and always holds working code. Each feature has its own short-lived branch, for example feature/webex-bot, feature/netconf-ops, and feature/tests-ci. Direct pushes to main are not allowed.

- Pull requests and code review: every change is merged through a pull request. At least one teammate who did not write the code must review it and approve it before it is merged. The QA/ Testing Engineer checks that tests pass, and the Scrum Leader checks that the work matches the backlog item.

- Merge conflicts: conflicts were resolved on the feature branch by first pulling the latest main, discussing the overlap with the other author, and re-running the tests before the pull request was updated. [Describe one real conflict the team encountered and how it was resolved.]

- Commit practice: short, descriptive commit messages, with one logical change per commit.

## 4.4 Testing and CI/CD => andrea

Test plan. Testing combines automated unit tests with manual end-to-end verification on the lab device.

| ID | Test case | Type | Expected result |
| --- | --- | --- | --- |
| T1 | Parse a valid /desc command | Unit | Interface and text are extracted correctly |
| T2 | Reject an invalid interface name or | Unit | The validator returns an error and no |
|   | an empty description |   | NETCONF call is made |
| T3 | Reject an unapproved Webex user | Unit | The bot refuses the command |
| T4 | Build the edit-config XML for each of | Unit | The XML matches the expected template |
|   | the three changes |   |   |
| T5 | The before/after comparison detects | Unit | The difference is reported correctly |
|   | the changed value | (mocked |   |
|   |   | device) |   |
| T6 | The NETCONF connection fails | Unit | The bot reports a clear error and does |
|   |   | (mocked) | not crash |
| T7 | End-to-end: /desc on a real interface Manual |   | The running-config changes and the bot |
|   |   |   | confirms in Webex |
| T8 | End-to-end: /shutdown and /enable | Manual | The interface state changes and is |
|   |   |   | verified |
| T9 | End-to-end: /hostname | Manual | The hostname changes and is verified |


Unit testing. The tests were written with Python's unittest framework. The unittest.mock library replaces the ncclient session and the Webex HTTP calls, so the tests run quickly and do not need the lab

device or an internet connection.

Jenkins pipeline. A Jenkins job is connected to the GitHub repository through a webhook. When a new

commit is pushed, GitHub notifies Jenkins, and Jenkins runs the stages defined in the Jenkinsfile:

- 1. Checkout: pull the latest code from GitHub.

- 2. Install: create a virtual environment and install the requirements.

- 3. Lint: run a style check such as flake8.

- 4. Test: run the unit tests and publish the results.

- 5. Notify: report the build success or failure. [Optional: post the status to the Webex space.]

A failed build blocks the pull request from being merged until the problem is fixed. [Insert a screenshot of a Jenkins build triggered by a commit.]

## 5. Conclusion with Recommendation => ky

## Conclusion

[Complete this section after the project is finished.] The project [met / partly met] its general objective. The bot receives commands in a Webex room, applies the three configuration changes through NETCONF, verifies the running-config, and confirms the result. The unit tests run automatically in Jenkins

on each commit, and the team used Scrum and GitHub throughout.

Technical challenges and solutions. [Describe two or three real problems, for example: NETCONF not enabled or not reachable on the device and how it was fixed; XML namespace or YANG path errors in edit-config; webhook delivery to a local machine and the use of a tunnel; Jenkins failing to receive GitHub webhooks.]

Team challenges and solutions. [Describe real examples, for example: uneven workload in a three- person team, scheduling conflicts, or a disagreement about the design, and how the Scrum Leader and the team resolved them.]

Lessons learned. [Summarize what the team learned about NETCONF/YANG, REST APIs, Agile

collaboration, and automated testing.]

## Recommendations

Based on the product backlog, the following should be developed next:

- 1. Automatic rollback: back up the running-config before each change and restore it if the change or its verification fails.

- 2. More commands and models: VLAN, ACL, and routing changes using additional YANG models.

- 3. Multi-device support: an inventory of devices so the engineer can choose the target in the command.

- 4. Approval workflow: require a second engineer to approve high-impact changes in the Webex room.

- 5. Audit logging: record who requested each change, when, and the before/after configuration.


To scale the solution for an enterprise environment, the team recommends storing secrets in a vault, using role-based access linked to the corporate identity provider, hosting the bot behind a TLS-secured reverse proxy, adding a ticketing system integration, running the bot in a container, and expanding the Jenkins pipeline to include integration tests against a virtual lab topology.
