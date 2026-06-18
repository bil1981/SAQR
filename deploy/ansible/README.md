Ansible playbook for SIEM Dashboard
=================================

Files:
- `playbook.yml` : main playbook to deploy the app
- `inventory.ini` : example inventory (replace host and IP)

Before running
---------------
- Copy your `.env` and `.license` files into `deploy/ansible/files/` (create the directory).
  - `deploy/ansible/files/.env`
  - `deploy/ansible/files/.license`
- Or set `repo_url` variable in the playbook to clone directly on the remote host.

Run the playbook
----------------
From the repo root:

```bash
cd deploy/ansible

# Example 1: using local files with HTTP only
ansible-playbook -i inventory.ini playbook.yml

# Example 2: clone from git on the remote host
ansible-playbook -i inventory.ini playbook.yml -e "repo_url=https://github.com/your/repo.git"

# Example 3: with HTTPS (certbot/Let's Encrypt)
ansible-playbook -i inventory.ini playbook.yml \
  -e "ssl_domain=example.com" \
  -e "ssl_email=admin@example.com"

# Example 4: with git clone AND HTTPS
ansible-playbook -i inventory.ini playbook.yml \
  -e "repo_url=https://github.com/your/repo.git" \
  -e "ssl_domain=example.com" \
  -e "ssl_email=admin@example.com"
```

Variables
---------
- `app_user` : system user (default: `siem`)
- `app_dir` : app deployment path (default: `/opt/siem-dashboard`)
- `repo_url` : git repository URL (empty = no clone, use local files)
- `repo_version` : git version/tag to checkout (default: `HEAD`)
- `ssl_domain` : domain for HTTPS (empty = HTTP only)
- `ssl_email` : email for Let's Encrypt renewal notifications

Features
--------
- Installs all system packages (dnf).
- Creates application user and directories.
- Deploys code (git clone or local sync).
- Creates Python virtualenv and installs requirements.
- Copies `.env` and `.license` from `files/` subdirectory.
- Installs systemd unit and nginx reverse proxy config.
- Configures SELinux and firewall.
- **New:** Installs certbot and auto-obtains Let's Encrypt certificate (if `ssl_domain` provided).
- **New:** Runs post-deployment health checks:
  - HTTP health endpoint check
  - Dashboard home page smoke test
  - Search page smoke test

Post-deployment
---------------
- The playbook output displays health check results.
- If HTTPS was configured, you can access:
  - `https://{{ ssl_domain }}/`
  - `https://{{ ssl_domain }}/search/`
- Certbot renewal runs automatically via systemd timer.

Notes
-----
- The playbook requires `ansible` and `rsync` on the control machine.
- The playbook runs tasks as root on the remote host (`become: true`).
- If HTTPS setup fails, configure manually with `certbot --nginx -d your.domain`.
- Adjust packages list if your target distribution differs.

