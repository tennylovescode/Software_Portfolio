# Home SOC Lab — Wazuh + Windows + Linux

This guide describes how to turn the alert-triage project into a small, isolated detection lab. It is a deployment guide, not evidence that the lab has already been installed or that the exercises have been executed.

## Lab topology

- Wazuh all-in-one server (manager, indexer, dashboard)
- Windows 10/11 evaluation VM with Wazuh agent and Sysmon
- Ubuntu LTS VM with Wazuh agent and SSH authentication logging
- Python SOC Alert Triage tool on the host or a separate analysis VM

Use a host-only or internal virtual network for the VMs. Do not expose the Wazuh dashboard, agent ports, RDP, or SSH to the public internet. Use snapshots before each exercise.

## Hardware planning

A 2017 Intel iMac can have materially different RAM and storage configurations. Check **Apple menu → About This Mac** before choosing a deployment. An all-in-one Wazuh server plus two endpoint VMs can be demanding.

- 8 GB host RAM: do not attempt all three full VMs simultaneously. Use one endpoint at a time, or use a separate machine for the Wazuh server.
- 16 GB host RAM: start with a lightweight lab and allocate conservatively; monitor host memory pressure.
- 32 GB host RAM or more: a more comfortable three-VM setup may be possible, depending on CPU and free disk space.

Leave memory for macOS. Use at least 60–100 GB free disk space if you intend to keep multiple VM snapshots. These are planning estimates, not vendor minimum requirements.

## Suggested setup order

1. Install a hypervisor compatible with your macOS version and Intel Mac.
2. Create an Ubuntu Server VM for the Wazuh all-in-one deployment.
3. Follow the official Wazuh quickstart installation instructions: https://documentation.wazuh.com/current/quickstart.html
4. Keep the dashboard reachable only from the host-only network. Store generated credentials securely.
5. Create a Windows evaluation VM and install Sysmon using Microsoft's official documentation: https://learn.microsoft.com/sysinternals/downloads/sysmon
6. Install and enrol the Wazuh Windows agent using the Wazuh agent deployment guide: https://documentation.wazuh.com/current/installation-guide/wazuh-agent/index.html
7. Create an Ubuntu endpoint VM, install the Wazuh agent, and enrol it using the same official agent guide.
8. Copy `wazuh-local-rules.xml` from this folder into the Wazuh manager's local rules configuration (commonly `/var/ossec/etc/rules/local_rules.xml`). Validate XML and restart the manager using the current Wazuh documentation.
9. Confirm that both agents are active and that endpoint events arrive in the dashboard.
10. Export a small alert sample as JSON and process it with `../triage.py`.

Wazuh installation commands and package names can change. Follow the official documentation for the current release rather than blindly copying commands from an old blog post.

## Safe exercise plan

Run only inside your isolated lab, on systems you own or are explicitly authorised to test. Take a VM snapshot first.

| Exercise | Goal | Evidence to collect |
|---|---|---|
| Repeated failed SSH logins | Validate authentication monitoring | Wazuh alert, source IP, timestamps |
| Benign PowerShell execution | Validate Sysmon process telemetry | Event ID 1 and process command line |
| Atomic Red Team T1059.001 | Test PowerShell execution visibility | Atomic test ID, Sysmon event, Wazuh alert |
| Atomic Red Team T1547.001 | Test detection of a controlled Run-key modification | Registry event telemetry and Wazuh alert |

Atomic Red Team: https://github.com/redcanaryco/atomic-red-team

Before running any Atomic test, read that test's prerequisites, commands, cleanup instructions, and expected side effects. Select only tests that are explicitly documented as safe for your isolated environment. Do not run tests requiring real malware, credential theft, destructive actions, persistence outside the disposable VM, or external targets.

For T1547.001, use only a benign, clearly named test value in the disposable Windows VM and run the published cleanup step immediately after collecting evidence. Do not use this technique on a daily-use computer.

## Validation checklist

- [ ] Wazuh dashboard accessible only on the lab network
- [ ] Windows agent connected
- [ ] Linux agent connected
- [ ] Sysmon operational on Windows
- [ ] Custom rules loaded without errors
- [ ] Benign PowerShell event visible
- [ ] SSH failure alert visible
- [ ] Atomic test alert observed and recorded
- [ ] Cleanup completed and VM snapshot restored
- [ ] Exported Wazuh JSON successfully processed by the Python triage tool

## Evidence policy

Do not mark an exercise complete until you have captured the real timestamp, alert ID, agent, event details, screenshot, and outcome. Never invent detection results. Redact usernames, internal IPs, hostnames, tokens, and other personal or sensitive data before publishing screenshots.
