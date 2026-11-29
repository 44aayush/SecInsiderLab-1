# DOCKER_TASK.md: Lab 4, Task 4 (containerization and orchestration), manual steps

Slide 11 asks for three things:
1. Deploy a Docker container for an **Nginx** server.
2. Deploy a Docker container for an **Apache** server.
3. Deploy one more container and **ping** both servers, then **check whether the communication works**.

> Slide 11 also says: a group that reaches the **Best case** in Task 2 gets the full grade even without this task. That makes this task optional for us (`TASKS.md` D1/D3). It is still worth doing if time allows.

You run these steps yourself (Docker on the Windows host currently has problems). They work on **either**:
- **Windows**, with Docker Desktop in PowerShell, or
- the **Ubuntu VM** (50 GB disk, 8 GB RAM, 2 cores), in bash.

The `docker` commands are the same on both. Where the shells differ, both versions are shown. The images are small (about 60 MB in total).

Save screenshots as `Lab4/SS/T4_<n>_<name>.png` (the list is in step 7), then tell Claude to run `TASKS.md` T6.2.

---

## 0. Install Docker and check it

### Windows (PowerShell)

1. Install **Docker Desktop** with the **WSL 2** backend.
2. If Docker Desktop does not start ("Docker Engine stopped" or similar), try these in order, rechecking after each:

   ```powershell
   wsl --status
   ```
   ```powershell
   wsl --update
   ```
   ```powershell
   wsl --shutdown
   ```
   Then restart Docker Desktop.

   Other fixes:
   - Check that virtualization is enabled (Task Manager → Performance → CPU → "Virtualization: Enabled").
   - If WSL is missing, run `wsl --install` in an **admin** PowerShell and reboot.
   - Last resort: Docker Desktop → Troubleshoot → **Reset to factory defaults**.
3. Check:
   ```powershell
   docker version
   ```
   ```powershell
   docker run --rm hello-world
   ```

### Ubuntu VM (bash)

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
sudo usermod -aG docker $USER
newgrp docker            # or log out and back in
docker version
docker run --rm hello-world
```

Expected: `docker version` shows both **Client** and **Server**, and `hello-world` prints "Hello from Docker!".
**Screenshot T4_1.**

---

## 1. Pull the images

```
docker pull nginx:alpine
docker pull httpd:alpine
docker pull alpine:latest
docker images
```

`httpd` is the official Apache HTTP Server image. `alpine` is the small client that runs `ping` and `wget`.

---

## 2. Run the two servers

```
docker run -d --name nginx-srv  -p 8080:80 nginx:alpine
docker run -d --name apache-srv -p 8081:80 httpd:alpine
docker ps
```

Check both from the host:

| Windows (PowerShell) | Ubuntu (bash) |
|---|---|
| `curl.exe http://localhost:8080` | `curl http://localhost:8080` |
| `curl.exe http://localhost:8081` | `curl http://localhost:8081` |

Expected: Nginx returns "Welcome to nginx!", and Apache returns `<h1>It works!</h1>`.
**Screenshot T4_2** (`docker ps`) and **T4_3** (both curls).

---

## 3. Test 1: default bridge network, by IP and by name

Both servers are on Docker's default `bridge` network. Get their IPs:

**Windows (PowerShell):**
```powershell
$NGINX_IP  = docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' nginx-srv
$APACHE_IP = docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' apache-srv
$NGINX_IP; $APACHE_IP
```

**Ubuntu (bash):**
```bash
NGINX_IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' nginx-srv)
APACHE_IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' apache-srv)
echo $NGINX_IP $APACHE_IP
```

Ping both from a third container. The commands are the same in both shells; only the variable expands differently, and both forms work:

```
docker run --rm alpine ping -c 3 $NGINX_IP
docker run --rm alpine ping -c 3 $APACHE_IP
```

Expected: **0% packet loss** for both, so communication **is possible** by IP.
**Screenshot T4_4.**

Now ping by container name:

```
docker run --rm alpine ping -c 3 nginx-srv
```

Expected: `ping: bad address 'nginx-srv'`. The default bridge network has **no DNS for container names**, so this is **not possible**.
**Screenshot T4_5.**

---

## 4. Test 2: user-defined network, by name

```
docker network create labnet
docker network connect labnet nginx-srv
docker network connect labnet apache-srv
docker network inspect labnet
```

```
docker run --rm --network labnet alpine ping -c 3 nginx-srv
docker run --rm --network labnet alpine ping -c 3 apache-srv
docker run --rm --network labnet alpine sh -c "wget -qO- http://nginx-srv | head -n 4"
docker run --rm --network labnet alpine sh -c "wget -qO- http://apache-srv"
```

Expected: both pings get 0% loss. `wget` returns the Nginx welcome page and Apache's "It works!". A user-defined bridge has a built-in DNS, so communication **by name is possible**.
**Screenshot T4_6.**

---

## 5. Test 3: isolated network (communication blocked)

```
docker network create isolated
docker run --rm --network isolated alpine ping -c 3 -W 2 $NGINX_IP
docker run --rm --network isolated alpine ping -c 3 nginx-srv
```

Expected: **100% packet loss** for the IP, and `bad address` for the name. Docker isolates different bridge networks from each other, so communication across them is **not possible**.
**Screenshot T4_7.**

### Clean up steps 2–5 before step 6 (it frees ports 8080/8081)

```
docker rm -f nginx-srv apache-srv
docker network rm labnet isolated
```

---

## 6. Orchestration with Docker Compose

Create a folder holding a `docker-compose.yml` with this content:

```yaml
services:
  nginx:
    image: nginx:alpine
    ports: ["8080:80"]
    networks: [labnet]
  apache:
    image: httpd:alpine
    ports: ["8081:80"]
    networks: [labnet]
  client:
    image: alpine:latest
    command: ["sleep", "infinity"]
    networks: [labnet]
networks:
  labnet: {}
```

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Force docker-lab4 | Out-Null
@'
services:
  nginx:
    image: nginx:alpine
    ports: ["8080:80"]
    networks: [labnet]
  apache:
    image: httpd:alpine
    ports: ["8081:80"]
    networks: [labnet]
  client:
    image: alpine:latest
    command: ["sleep", "infinity"]
    networks: [labnet]
networks:
  labnet: {}
'@ | Set-Content -Encoding ascii docker-lab4\docker-compose.yml
Set-Location docker-lab4
```

**Ubuntu (bash):**
```bash
mkdir -p ~/docker-lab4 && cd ~/docker-lab4
cat > docker-compose.yml <<'EOF'
services:
  nginx:
    image: nginx:alpine
    ports: ["8080:80"]
    networks: [labnet]
  apache:
    image: httpd:alpine
    ports: ["8081:80"]
    networks: [labnet]
  client:
    image: alpine:latest
    command: ["sleep", "infinity"]
    networks: [labnet]
networks:
  labnet: {}
EOF
```

Run it (same commands on both, from inside the folder):

```
docker compose up -d
docker compose ps
docker compose exec client ping -c 3 nginx
docker compose exec client ping -c 3 apache
docker compose exec client sh -c "wget -qO- http://nginx | head -n 4"
docker compose exec client wget -qO- http://apache
```

Expected: all three services are `running`; both pings get 0% loss; both pages load. Compose puts every service on the same network and resolves the **service names**.
**Screenshot T4_8** (`compose ps` plus the pings and wgets).

Tear it down:

```
docker compose down
```

---

## 7. Screenshot checklist and results table for the report

| # | File | What it shows | Expected result |
|---|---|---|---|
| 1 | `SS/T4_1_install.png` | `docker version` + `hello-world` | Client + Server, "Hello from Docker!" |
| 2 | `SS/T4_2_ps.png` | `docker ps` | `nginx-srv` and `apache-srv` are Up |
| 3 | `SS/T4_3_curl.png` | curl to 8080 / 8081 | Nginx welcome page / "It works!" |
| 4 | `SS/T4_4_bridge_ip.png` | ping by IP on the default bridge | **works** (0% loss) |
| 5 | `SS/T4_5_bridge_name.png` | ping by name on the default bridge | **fails** (bad address: no DNS) |
| 6 | `SS/T4_6_labnet.png` | ping and wget by name on `labnet` | **works** |
| 7 | `SS/T4_7_isolated.png` | ping from the `isolated` network | **fails** (100% loss / bad address) |
| 8 | `SS/T4_8_compose.png` | Compose: ps, ping, wget by service name | **works** |

Final cleanup, if anything is left:

```
docker rm -f nginx-srv apache-srv
docker network rm labnet isolated
docker image prune -f
```

> **Note for the Ubuntu VM:** Docker adds its own bridges (`docker0`, `br-*`) and iptables rules. They do not affect the Lab 4 `veth0`/`atk` test bed, but never attach an XDP program to a Docker bridge by mistake. Use `--iface veth0`.
