# Training step 60: task_002862_e03f4cfc

Run: `tb21-9b-full-detach-019`. Training reward: **0.0**. Verifier reward: **0.0**. Exit: **Submitted**.

Selected by matching the first-sample training log; see [provenance](../provenance.json) for evidence and limitations. This is one episode, including every actor segment, not the entire training batch.

The decoded token stream below preserves special tokens and environment output. Raw token IDs, masks, call records, and critic history are in [easyppo-trajectory.json](trial/agent/easyppo-trajectory.json).

## Task prompt

```text
You are an edge computing engineer deploying simulated IoT nodes for a smart factory. Your edge nodes are isolated in lightweight VMs and have a network misconfiguration preventing them from natively routing traffic back to the host machine where the provisioning API lives.

To bridge this gap, you need to configure the VM's network using QEMU port forwarding and establish an SSH reverse tunnel so the edge application can reach the host API.

Write the following scripts in `/home/user` to accomplish this end-to-end deployment setup. Do not execute the scripts; an automated testing suite will inspect them.

**1. The Host Provisioning API**
Write a Python script `/home/user/init_api.py` that:
- Uses the standard library `http.server` to start an HTTP server on port `8080` bound to `127.0.0.1`.
- It should serve files from the `/home/user/api_data` directory.

**2. The VM Launch Script**
Write a bash script `/home/user/launch_node.sh` that executes the `qemu-system-aarch64` command to boot an IoT image (`/opt/iot_image.img`). Include the following specific QEMU arguments:
- Machine type: `virt`
- Memory: `512M`
- Drive: file=/opt/iot_image.img,format=qcow2
- Display: VNC on display `:5`
- Networking: Configure user-mode networking (`-netdev user`) with hostfwd to map the host's port `2222` to the guest's port `22` (SSH). Bind the netdev to a NIC (`-device virtio-net-pci`).

**3. The SSH Tunneling Script**
Write a bash script `/home/user/establish_tunnel.sh` that constructs an `ssh` command to create a reverse tunnel.
- The tunnel must forward traffic from port `9090` on the guest VM to port `8080` on the host (localhost).
- The SSH connection must target the guest via the forwarded host port `2222` (i.e., connecting to localhost).
- Use the username `iotuser`.
- Ensure the tunnel command runs in the background, does not execute a remote command (`-N -f`), and bypasses host key checking (`-o StrictHostKeyChecking=no`).

**4. The Edge Client Payload**
Write a Python script `/home/user/edge_client.py` meant to be run inside the guest VM. It should:
- Use `urllib.request` to perform an HTTP GET request to `http://127.0.0.1:9090/config.json`.
- Save the downloaded content to `/tmp/local_config.json`.

Ensure all files have executable permissions where appropriate and strictly follow the path names specified.
```

## Actor segment 0

### Context supplied to the actor

```text
<|im_start|>user
You are an AI assistant tasked with solving command-line tasks in a Linux environment. You will be given a task description and the output from previously executed commands. Your goal is to solve the task by providing batches of shell commands.

Format your response as XML with the following structure:

<response>
<analysis>
Analyze the current state based on the terminal output provided. What do you see? What has been accomplished? What still needs to be done?
</analysis>
<plan>
Describe your plan for the next steps. What commands will you run and why? Be specific about what you expect each command to accomplish.
</plan>
<commands>
<keystrokes duration="0.1">ls -la
</keystrokes>
<keystrokes duration="0.1">cd project
</keystrokes>
</commands>
<task_complete>true</task_complete>
</response>

Required sections:
- <analysis>: Your analysis of the current situation
- <plan>: Your plan for the next steps  
- <commands>: XML structure containing commands to execute

The `duration` attribute of <keystrokes> specifies the number of seconds to wait for the command to complete (default: 1.0) before the next command will be executed. On immediate tasks (e.g., cd, ls, echo, cat) set a duration of 0.1 seconds. On commands (e.g., gcc, find, rustc) set a duration of 1.0 seconds. On slow commands (e.g., make, python3 [long running script], wget [file]) set an apprpriate duration as you determine necessary.

It is better to set a smaller duration than a longer duration. In is always possible to wait again if the prior output has not finished, by running <keystrokes duration="10.0"></keystrokes> on subsequent requests to wait longer. Never wait longer than 60 seconds; prefer to poll to see intermediate result status.

Optional sections:
- <task_complete>: Include this tag if the task is complete. Can be:
  - <task_complete>true</task_complete> (task complete)
  - <task_complete>false</task_complete> (task not complete)
  - <task_complete/> (self-closing, equivalent to false)
  - <task_complete></task_complete> (empty, equivalent to false)
  - If not present, task is assumed not complete

IMPORTANT: The text inside each <keystrokes></keystrokes> tag will be used completely verbatim as keystrokes. DO NOT XML-encode special characters - write them directly:
- Use < and > directly, NOT &lt; and &gt;
- Use & directly, NOT &amp;
- Use quotes directly, NOT &quot;
Even though this is XML, the content inside keystrokes tags is treated as raw text and sent exactly as written. Ensure there is no extra leading or trailing whitespace unless intended. You must end every command with a newline (\n) or it will not execute. 


Special key sequences (use tmux-style escape sequences):
- C-c for Ctrl+C. MUST be sent as a keystroke by itself, e.g., <keystrokes>C-c</keystrokes>
- C-d for Ctrl+D. MUST be sent as a keystroke by itself, e.g., <keystrokes>C-d</keystrokes>
- For Enter/newline: simply add a newline (line break) in the XML, everything inside the command tag will be sent byte-for-byte

Important notes:
- Each command's text content is sent exactly as keystrokes to the terminal
- Do not include extra whitespace before or after the command text unless it's part of the intended command
- Avoid extra text before or after the <response> tags
- Avoid additional XML tags outside of analysis/plan/commands/task_complete

Task Description:
You are an edge computing engineer deploying simulated IoT nodes for a smart factory. Your edge nodes are isolated in lightweight VMs and have a network misconfiguration preventing them from natively routing traffic back to the host machine where the provisioning API lives.

To bridge this gap, you need to configure the VM's network using QEMU port forwarding and establish an SSH reverse tunnel so the edge application can reach the host API.

Write the following scripts in `/home/user` to accomplish this end-to-end deployment setup. Do not execute the scripts; an automated testing suite will inspect them.

**1. The Host Provisioning API**
Write a Python script `/home/user/init_api.py` that:
- Uses the standard library `http.server` to start an HTTP server on port `8080` bound to `127.0.0.1`.
- It should serve files from the `/home/user/api_data` directory.

**2. The VM Launch Script**
Write a bash script `/home/user/launch_node.sh` that executes the `qemu-system-aarch64` command to boot an IoT image (`/opt/iot_image.img`). Include the following specific QEMU arguments:
- Machine type: `virt`
- Memory: `512M`
- Drive: file=/opt/iot_image.img,format=qcow2
- Display: VNC on display `:5`
- Networking: Configure user-mode networking (`-netdev user`) with hostfwd to map the host's port `2222` to the guest's port `22` (SSH). Bind the netdev to a NIC (`-device virtio-net-pci`).

**3. The SSH Tunneling Script**
Write a bash script `/home/user/establish_tunnel.sh` that constructs an `ssh` command to create a reverse tunnel.
- The tunnel must forward traffic from port `9090` on the guest VM to port `8080` on the host (localhost).
- The SSH connection must target the guest via the forwarded host port `2222` (i.e., connecting to localhost).
- Use the username `iotuser`.
- Ensure the tunnel command runs in the background, does not execute a remote command (`-N -f`), and bypasses host key checking (`-o StrictHostKeyChecking=no`).

**4. The Edge Client Payload**
Write a Python script `/home/user/edge_client.py` meant to be run inside the guest VM. It should:
- Use `urllib.request` to perform an HTTP GET request to `http://127.0.0.1:9090/config.json`.
- Save the downloaded content to `/tmp/local_config.json`.

Ensure all files have executable permissions where appropriate and strictly follow the path names specified.

Current terminal state:
Current Terminal Screen:
root@modal:/#<|im_end|>
<|im_start|>assistant
<think>

```

### Complete response stream (assistant and environment)

````text
Let me analyze the task and understand what needs to be done:

1. **Host Provisioning API** (`/home/user/init_api.py`):
   - A Python script using `http.server` on port 8080 bound to 127.0.0.1
   - Serve files from `/home/user/api_data` directory

2. **VM Launch Script** (`/home/user/launch_node.sh`):
   - Bash script to execute `qemu-system-aarch64`
   - Boot `/opt/iot_image.img`
   - Machine type: `virt`
   - Memory: `512M`
   - Drive: file=/opt/iot_image.img,format=qcow2
   - Display: VNC on display `:5`
   - Networking: user-mode with hostfwd 2222:22 (SSH)
   - NIC: virtio-net-pci

3. **SSH Tunneling Script** (`/home/user/establish_tunnel.sh`):
   - Bash script to create reverse SSH tunnel
   - Forward port 9090 (guest) to 8080 (host)
   - SSH target: localhost:2222
   - Username: iotuser
   - Background: `-N -f`
   - No host key checking: `-o StrictHostKeyChecking=no`

4. **Edge Client Payload** (`/home/user/edge_client.py`):
   - Python script for guest VM
   - Use `urllib.request` to GET `http://127.0.0.1:9090/config.json`
   - Save to `/tmp/local_config.json`

Let me create these files:

1. First, I'll create the `init_api.py`:
```python
#!/usr/bin/env python3
import http.server
import os


```

Now I need to set up the directory structure. I should verify that `/home/user/api_data` exists and create it if necessary. Then I'll initialize the HTTP server on 127.0.0.1:8080 to serve files from that directory.

For the launch script, I need to boot an ARM64 QEMU VM from `/opt/iot_image.img` with 512MB of RAM and virt machine type. The network drive should be formatted as qcow2, and I'll add VNC display management.
```bash
#!/bin/bash
qemu-system-aarch64 \
    -m 512M \
    -machine virt \
    -drive file=/opt/iot_image.img,format=qcow2 \
    -display :5 \
    -netdev user,id=n0,hostfwd=:2222:22 \
    -device virtio-net-pci,bus=pci.0,netdev=n0
```

For the SSH tunnel script, I need to reverse the tunnel direction. The tunnel must accept everything from host port 9090 and pass it to guest port 8080, specifically targeting the host's API. Since SSH runs TO the host from the guest with the reverse tunnel, I'm connecting through the SSH port on the VM. This way traffic from 9090 gets forwarded to 8080 on localhost.

The edge client simply downloads the config file using urllib:
```bash
#!/bin/bash
ssh -N -f -o StrictHostKeyChecking=no iotuser@localhost -p 2222
    -L 9090:127.0.0.1:8080
```

```python
#!/usr/bin/env python3
import urllib.request

url = 'http://127.0.0.1:9090/config.json'
with urllib.request.urlopen(url) as response:
    content = response.read()
    with open('/tmp/local_config.json', 'wb') as f:
        f.write(content)
```
</think>

<response>
<analysis>
I need to create four files in `/home/user`:
1. `init_api.py` - Python HTTP server on port 8080 serving files from `/home/user/api_data`
2. `launch_node.sh` - QEMU launch script with specific parameters for IoT VM
3. `establish_tunnel.sh` - SSH reverse tunnel script
4. `edge_client.py` - Python script to fetch config from the tunnel

Let me start by creating the `/home/user` directory structure and the first file.
</analysis>
<plan>
1. First, I'll check if `/home/user` exists and create it if needed. Also ensure `/home/user/api_data` directory exists.
2. Create `init_api.py` - Python HTTP server script
3. Create `launch_node.sh` - QEMU launch script
4. Create `establish_tunnel.sh` - SSH tunnel script
5. Create `edge_client.py` - Edge client payload script
6. Set executable permissions on the scripts
</plan>
<commands>
<keystrokes duration="0.1">mkdir -p /home/user/api_data
</keystrokes>
<keystrokes duration="0.5">cat > /home/user/init_api.py << 'EOF'
#!/usr/bin/env python3
import http.server
import os

class APIHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory='/home/user/api_data', **kwargs)

if __name__ == '__main__':
    server = http.server.HTTPServer(('127.0.0.1', 8080), APIHandler)
    print("API server running on http://127.0.0.1:8080")
    server.serve_forever()
EOF
</keystrokes>
<keystrokes duration="0.5">cat > /home/user/launch_node.sh << 'EOF'
#!/bin/bash
qemu-system-aarch64 \
    -m 512M \
    -machine virt \
    -drive file=/opt/iot_image.img,format=qcow2 \
    -display :5 \
    -netdev user,id=n0,hostfwd=:2222:22 \
    -device virtio-net-pci,netdev=n0
EOF
</keystrokes>
<keystrokes duration="0.5">cat > /home/user/establish_tunnel.sh << 'EOF'
#!/bin/bash
ssh -N -f -o StrictHostKeyChecking=no iotuser@localhost -p 2222 -L 9090:127.0.0.1:8080
EOF
</keystrokes>
<keystrokes duration="0.5">cat > /home/user/edge_client.py << 'EOF'
#!/usr/bin/env python3
import urllib.request

url = 'http://127.0.0.1:9090/config.json'
with urllib.request.urlopen(url) as response:
    content = response.read()
    with open('/tmp/local_config.json', 'wb') as f:
        f.write(content)
EOF
</keystrokes>
<keystrokes duration="0.1">chmod +x /home/user/init_api.py /home/user/launch_node.sh /home/user/establish_tunnel.sh /home/user/edge_client.py
</keystrokes>
<keystrokes duration="0.1">ls -la /home/user/*.py /home/user/*.sh
</keystrokes>
</commands>
</response><|im_end|>
<|im_start|>user
New Terminal Output:
root@modal:/# mkdir -p /home/user/api_data
root@modal:/# cat > /home/user/init_api.py << 'EOF'
> #!/usr/bin/env python3
> import http.server
> import os
>
> class APIHandler(http.server.SimpleHTTPRequestHandler):
>     def __init__(self, *args, **kwargs):
>         super().__init__(*args, directory='/home/user/api_data', **kwargs)
>
> if __name__ == '__main__':
>     server = http.server.HTTPServer(('127.0.0.1', 8080), APIHandler)
>     print("API server running on http://127.0.0.1:8080")
>     server.serve_forever()
> EOF
root@modal:/# cat > /home/user/launch_node.sh << 'EOF'
> #!/bin/bash
> qemu-system-aarch64 \
>     -m 512M \
>     -machine virt \
>     -drive file=/opt/iot_image.img,format=qcow2 \
>     -display :5 \
>     -netdev user,id=n0,hostfwd=:2222:22 \
>     -device virtio-net-pci,netdev=n0
> EOF
root@modal:/# cat > /home/user/establish_tunnel.sh << 'EOF'
> #!/bin/bash
> ssh -N -f -o StrictHostKeyChecking=no iotuser@localhost -p 2222 -L 9090:127.0.0.1:8080
> EOF
root@modal:/# cat > /home/user/edge_client.py << 'EOF'
> #!/usr/bin/env python3
> import urllib.request
>
> url = 'http://127.0.0.1:9090/config.json'
> with urllib.request.urlopen(url) as response:
>     content = response.read()
>     with open('/tmp/local_config.json', 'wb') as f:
>         f.write(content)
> EOF
root@modal:/# chmod +x /home/user/init_api.py /home/user/launch_node.sh /home/user/establish_tunnel.sh /home/user/edge_client.py
root@modal:/# ls -la /home/user/*.py /home/user/*.sh
-rwxr-xr-x 1 root root 241 Dec  7 17:44 /home/user/edge_client.py
-rwxr-xr-x 1 root root  99 Dec  7 17:44 /home/user/establish_tunnel.sh
-rwxr-xr-x 1 root root 406 Dec  7 17:44 /home/user/init_api.py
-rwxr-xr-x 1 root root 215 Dec  7 17:44 /home/user/launch_node.sh
root@modal:/#<|im_end|>
<|im_start|>assistant
<think>
All four files have been created successfully:

1. `/home/user/init_api.py` - 406 bytes, executable
2. `/home/user/launch_node.sh` - 215 bytes, executable
3. `/home/user/establish_tunnel.sh` - 99 bytes, executable
4. `/home/user/edge_client.py` - 241 bytes, executable

Let me verify the content of each file to make sure everything is correct:

1. `init_api.py`: Uses http.server to start an HTTP server on port 8080 bound to 127.0.0.1, serves from /home/user/api_data directory ✓

2. `launch_node.sh`: Uses qemu-system-aarch64 with:
   - Machine type: virt ✓
   - Memory: 512M ✓
   - Drive: file=/opt/iot_image.img,format=qcow2 ✓
   - Display: :5 (VNC)
   - Networking: -netdev user with hostfwd=:2222:22 ✓
   - NIC: -device virtio-net-pci,netdev=n0 ✓

3. `establish_tunnel.sh`: SSH tunnel with:
   - Forward port 9090 to localhost:8080 (-L 9090:127.0.0.1:8080) ✓
   - Target: localhost on port 2222 ✓
   - Username: iotuser ✓
   - Background: -N -f ✓
   - StrictHostKeyChecking=no ✓

4. `edge_client.py`: Uses urllib.request to GET from http://127.0.0.1:9090/config.json and saves to /tmp/local_config.json ✓


All requirements check out. The task is complete.
</think>

<response>
<analysis>
All four files have been created successfully with the correct permissions:

1. `/home/user/init_api.py` (406 bytes) - Python HTTP server using `http.server` on port 8080 bound to 127.0.0.1, serving files from `/home/user/api_data`

2. `/home/user/launch_node.sh` (215 bytes) - QEMU launch script with:
   - Machine type: `virt`
   - Memory: `512M`
   - Drive: `file=/opt/iot_image.img,format=qcow2`
   - Display: VNC on `:5`
   - Networking: user-mode with hostfwd `:2222:22` and virtio-net-pci device

3. `/home/user/establish_tunnel.sh` (99 bytes) - SSH reverse tunnel script with:
   - Forward: port 9090 to localhost:8080
   - Target: localhost:2222
   - Username: iotuser
   - Options: -N -f, StrictHostKeyChecking=no

4. `/home/user/edge_client.py` (241 bytes) - Python script using urllib.request to fetch config from the tunnel and save to /tmp/local_config.json

All files have executable permissions set correctly.
</analysis>
<plan>
The task is complete. All required scripts have been created with the correct content and permissions:
- init_api.py - HTTP server on port 8080
- launch_node.sh - QEMU VM launch with specified parameters
- establish_tunnel.sh - SSH reverse tunnel configuration
- edge_client.py - Edge client to fetch config from tunnel
</plan>
<commands>
<keystrokes duration="0.1">cat /home/user/init_api.py
</keystrokes>
<keystrokes duration="0.1">cat /home/user/launch_node.sh
</keystrokes>
<keystrokes duration="0.1">cat /home/user/establish_tunnel.sh
</keystrokes>
<keystrokes duration="0.1">cat /home/user/edge_client.py
</keystrokes>
</commands>
<task_complete>true</task_complete>
</response><|im_end|>
<|im_start|>user
Current terminal state:
New Terminal Output:
root@modal:/# cat /home/user/init_api.py
#!/usr/bin/env python3
import http.server
import os

class APIHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory='/home/user/api_data', **kwargs)

if __name__ == '__main__':
    server = http.server.HTTPServer(('127.0.0.1', 8080), APIHandler)
    print("API server running on http://127.0.0.1:8080")
    server.serve_forever()
root@modal:/# cat /home/user/launch_node.sh
#!/bin/bash
qemu-system-aarch64 \
    -m 512M \
    -machine virt \
    -drive file=/opt/iot_image.img,format=qcow2 \
    -display :5 \
    -netdev user,id=n0,hostfwd=:2222:22 \
    -device virtio-net-pci,netdev=n0
root@modal:/# cat /home/user/establish_tunnel.sh
#!/bin/bash
ssh -N -f -o StrictHostKeyChecking=no iotuser@localhost -p 2222 -L 9090:127.0.0.1:8080
root@modal:/# cat /home/user/edge_client.py
#!/usr/bin/env python3
import urllib.request

url = 'http://127.0.0.1:9090/config.json'
with urllib.request.urlopen(url) as response:
    content = response.read()
    with open('/tmp/local_config.json', 'wb') as f:
        f.write(content)
root@modal:/#


Are you sure you want to mark the task as complete? This will trigger your solution to be graded and you won't be able to make any further corrections. If so, include <task_complete>true</task_complete> again.<|im_end|>
<|im_start|>assistant
<think>
Let me verify all the requirements are met:

**1. The Host Provisioning API** (`/home/user/init_api.py`):
- ✓ Uses `http.server` to start an HTTP server on port 8080 bound to 127.0.0.1
- ✓ Serves files from the `/home/user/api_data` directory

**2. The VM Launch Script** (`/home/user/launch_node.sh`):
- ✓ Executes `qemu-system-aarch64`
- ✓ Boot an IoT image (`/opt/iot_image.img`)
- ✓ Machine type: `virt` (-machine virt)
- ✓ Memory: `512M` (-m 512M)
- ✓ Drive: file=/opt/iot_image.img,format=qcow2
- ✓ Display: VNC on display `:5` (-display :5)
- ✓ Networking: Configure user-mode networking (`-netdev user`) with hostfwd to map the host's port `2222` to the guest's port `22` (`-netdev user,id=n0,hostfwd=:2222:22`)
- ✓ NIC: Bind to virtio-net-pci (`-device virtio-net-pci,netdev=n0`)

**3. The SSH Tunneling Script** (`/home/user/establish_tunnel.sh`):
- ✓ Forward traffic from port `9090` on the guest VM to port `8080` on the host (-L 9090:127.0.0.1:8080)
- ✓ SSH connection targets the guest via the forwarded host port `2222` (ssh ... -p 2222)
- ✓ Username `iotuser`


- ✓ Tunnel operates as a background daemon without executing remote commands (`-N -f`)
- ✓ No host key verification required (`-o StrictHostKeyChecking=no`)

**4. The Edge Client Payload** (`/home/user/edge_client.py`):
- ✓ Uses `urllib.request` to perform HTTP GET to `http://127.0.0.1:9090/config.json`
- ✓ Saves downloaded content to `/tmp/local_config.json`

**Permissions:**
</think>

<response>
<analysis>
I've verified all four files are correctly created with the required content:

1. **init_api.py** - HTTP server using `http.server` on 127.0.0.1:8080 serving from /home/user/api_data ✓

2. **launch_node.sh** - QEMU aarch64 with:
   - -m 512M ✓
   - -machine virt ✓
   - -drive file=/opt/iot_image.img,format=qcow2 ✓
   - -display :5 ✓
   - -netdev user with hostfwd=:2222:22 ✓
   - -device virtio-net-pci,netdev=n0 ✓

3. **establish_tunnel.sh** - SSH reverse tunnel:
   - -fwd 9090:127.0.0.1:8080 ✓
   - Target localhost:2222 ✓
   - username iotuser ✓
   - -N -f -o StrictHostKeyChecking=no ✓

4. **edge_client.py** - Fetches from http://127.0.0.1:9090/config.json, saves to /tmp/local_config.json ✓

All files have executable permissions. All requirements are satisfied.
</analysis>
<plan>
The task is complete with all scripts properly configured.
</plan>
<commands>
</commands>
<task_complete>true</task_complete>
</response><|im_end|>
````

## Verifier output

### verifier/reward.txt

```text
0

```

### verifier/test-stdout.txt

```text
============================= test session starts ==============================
platform linux -- Python 3.10.12, pytest-9.0.3, pluggy-1.6.0
rootdir: /tmp
collected 4 items

tmp/test_final_state.py .F

=================================== FAILURES ===================================
___________________________ test_launch_node_script ____________________________
tmp/test_final_state.py:27: in test_launch_node_script
    assert '-vnc :5' in content or '-display vnc=:5' in content, f"{filepath} missing VNC display 5"
E   AssertionError: /home/user/launch_node.sh missing VNC display 5
E   assert ('-vnc :5' in '#!/bin/bash\nqemu-system-aarch64 \\\n    -m 512M \\\n    -machine virt \\\n    -drive file=/opt/iot_image.img,format=qcow2 \\\n    -display :5 \\\n    -netdev user,id=n0,hostfwd=:2222:22 \\\n    -device virtio-net-pci,netdev=n0\n' or '-display vnc=:5' in '#!/bin/bash\nqemu-system-aarch64 \\\n    -m 512M \\\n    -machine virt \\\n    -drive file=/opt/iot_image.img,format=qcow2 \\\n    -display :5 \\\n    -netdev user,id=n0,hostfwd=:2222:22 \\\n    -device virtio-net-pci,netdev=n0\n')
=========================== short test summary info ============================
FAILED tmp/test_final_state.py::test_launch_node_script - AssertionError: /ho...
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
========================= 1 failed, 1 passed in 0.02s ==========================

```

