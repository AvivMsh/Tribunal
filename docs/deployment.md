# Deployment

How the Tribunal is put online for grading, on Amazon Lightsail. It has run at
https://tribunal.amazonlightsail.com since 27 December 2026.

**Visitor → HTTPS → Lightsail distribution → HTTP → one small server → OpenRouter**

The reasons and accepted trade-offs are in [SPECIFICATION.md](../SPECIFICATION.md),
section 8.5. It costs about $7.50 a month: $5.00 for the server and $2.50 for the
distribution, plus the cost of runs. The AWS account is on the Free plan, whose credits are
expected to cover AWS's part. That plan ends on 29 April 2027, and the site goes offline with it.

The steps below describe the AWS console. The actual deployment made the same choices with
AWS CLI. The names are `tribunal` (server), `tribunal-ip` (static IP), `tribunal-key` (SSH
key) and `tribunal-web` (distribution).

## 1. OpenRouter key
Create a separate key for the website, with a **$1 limit that resets daily**. Keep automatic
top-up off. Never write the key in a file of this project.

## 2. Server
In the Lightsail console, create an instance:
- Region Stockholm (Frankfurt was planned, but a policy of this AWS account blocks it),
  platform Linux, blueprint **Ubuntu 24.04 LTS** (operating system only)
- Plan: $5.00 a month, with public IPv4
- Name: `tribunal`

Then create a static IP and attach it to the instance. The firewall needs SSH (22) and
HTTP (80), and nothing else.

## 3. Application
Open the instance's browser terminal and paste:

```
sudo apt-get update && sudo apt-get install -y git python3-venv
sudo git clone --branch main https://github.com/AvivMsh/Tribunal /opt/tribunal
sudo python3 -m venv /opt/tribunal/.venv
sudo /opt/tribunal/.venv/bin/pip install -r /opt/tribunal/requirements.txt
sudo useradd --system --no-create-home --shell /usr/sbin/nologin tribunal
sudo chown -R tribunal:tribunal /opt/tribunal/runs
sudo cp /opt/tribunal/deploy/tribunal.service /etc/systemd/system/
```

## 4. Key on the server
Paste this line **alone**. Then paste the key and press Enter. Nothing is shown while you do.

```
read -rsp "OpenRouter key: " K; echo; printf 'OPENROUTER_API_KEY=%s\n' "$K" | sudo sh -c 'umask 077; cat > /etc/tribunal.env'; unset K
```

Then start the application, now and after every reboot:

```
sudo systemctl daemon-reload
sudo systemctl enable --now tribunal
sleep 3; systemctl is-active tribunal; curl -s http://localhost/api/models | grep -o '"key_set":[a-z]*'
```

It should print `active` and `"key_set":true`.

## 5. HTTPS address
In the Lightsail console, create a distribution:
- Origin: the instance `tribunal`, with the protocol **HTTP only**
- Caching: **cache nothing**, without exceptions
- Allowed methods: **GET, HEAD, OPTIONS, PUT, PATCH, POST and DELETE**, so that runs can start
- Plan: 50 GB, $2.50 a month

Then add a free web address ending in `.amazonlightsail.com` and attach it to the
distribution. Lightsail creates the certificate.

## 6. Check
On the public address: HTTPS works, the models and saved runs are listed, both files download,
no answer comes from a cache, and saved runs are still there after a restart. This is gate M5;
the result goes in [reviews.md](reviews.md).

## Maintenance
| Task | Command |
|---|---|
| Show the log | `sudo journalctl -u tribunal -n 50` |
| Restart | `sudo systemctl restart tribunal` |
| Install a new version | `sudo git -C /opt/tribunal pull --ff-only && sudo systemctl restart tribunal` |
| Replace the key | Repeat step 4, then restart |

## After grading
Download the online runs. Then delete the web address, the distribution, the instance, the
static IP, the SSH key and the website's OpenRouter key. A stopped instance is still billed.
