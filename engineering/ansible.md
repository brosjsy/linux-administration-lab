# Ansible · deploy, detect drift and recover

[All engineering labs](README.md) · [Migration runbooks](migrations.md)

Roll out configuration to three local inventory aliases. Each writes to its own directory. Practice roles, templates, handlers, validation, check mode, emergency overrides and a failed deployment.

**Requirements** · Ansible Core 2.16 or later, Python 3 and OpenSSL. Install ansible-core with apt or dnf when available. Run as an ordinary user.

## Prepare

Start a fresh Bash session in a disposable Ubuntu VM. Follow the [common setup](README.md#run-a-lab) before running these commands. Stay in this shell and work in order.

```bash
mkdir -p roles/web/{tasks,templates,handlers,defaults} group_vars state
cat > hosts <<'EOF'
[edge]
web1
web2
[worker]
jobs1
[all:vars]
ansible_connection=local
ansible_python_interpreter=/usr/bin/python3
EOF
printf '[defaults]\ninventory=./hosts\nretry_files_enabled=False\n' > ansible.cfg
printf 'app_port: 8000\nrelease: blue\n' > roles/web/defaults/main.yml
echo 'app_port: 8080' > group_vars/edge.yml
cat > roles/web/templates/app.j2 <<'EOF'
node={{ inventory_hostname }}
port={{ app_port }}
release={{ release }}
EOF
cat > roles/web/tasks/main.yml <<'EOF'
- name: Guard service port
  ansible.builtin.assert:
    that: app_port | int >= 1024 and app_port | int < 65536
  tags: always
- name: Prepare private directory
  ansible.builtin.file:
    path: "{{ playbook_dir }}/state/{{ inventory_hostname }}"
    state: directory
    mode: '0700'
  tags: provision
- name: Render application configuration
  ansible.builtin.template:
    src: app.j2
    dest: "{{ playbook_dir }}/state/{{ inventory_hostname }}/app.conf"
    mode: '0600'
  notify: Mark reload
  tags: config
EOF
cat > roles/web/handlers/main.yml <<'EOF'
- name: Mark reload
  ansible.builtin.copy:
    content: "{{ release }}\n"
    dest: "{{ playbook_dir }}/state/{{ inventory_hostname }}/last_reload"
    mode: '0600'
EOF
printf '%s\n' '- hosts: all' '  gather_facts: false' '  serial: 1' '  roles: [web]' > deploy.yml
```

## ansible-01 · Verify the controller reads this lab

```bash
ansible --version | sed -n '1,3p'
```

**Check** · Check the configuration path before running any plays.

<!-- expect: ansible.cfg -->
![Terminal output for ansible-01 · Verify the controller reads this lab](screens/ansible-01.png)

## ansible-02 · Map groups to owners

```bash
ansible-inventory --graph
```

**Check** · Expect two edge nodes and one worker.

<!-- expect: jobs1 -->
![Terminal output for ansible-02 · Map groups to owners](screens/ansible-02.png)

## ansible-03 · Inspect an edge variable

```bash
ansible-inventory --host web1
```

**Check** · The edge group overrides the default.

<!-- expect: 8080 -->
![Terminal output for ansible-03 · Inspect an edge variable](screens/ansible-03.png)

## ansible-04 · Check a worker for inherited settings

```bash
ansible-inventory --host jobs1
```

**Check** · Role defaults are applied during the play.

<!-- expect: ansible_connection -->
![Terminal output for ansible-04 · Check a worker for inherited settings](screens/ansible-04.png)

## ansible-05 · Scope an emergency maintenance window

```bash
ansible 'all:!worker' --list-hosts
```

**Check** · Only the two web aliases qualify.

<!-- expect: web2 -->
![Terminal output for ansible-05 · Scope an emergency maintenance window](screens/ansible-05.png)

## ansible-06 · Check Python module execution

```bash
ansible all -m ping -o
```

**Check** · Every alias should return pong.

<!-- expect: pong -->
![Terminal output for ansible-06 · Check Python module execution](screens/ansible-06.png)

## ansible-07 · Collect distribution facts

```bash
ansible web1 -m setup -a 'filter=ansible_distribution'
```

**Check** · Use the distribution to select package names.

<!-- expect: ansible_distribution -->
![Terminal output for ansible-07 · Collect distribution facts](screens/ansible-07.png)

## ansible-08 · Validate the new role

```bash
ansible-playbook deploy.yml --syntax-check
```

**Check** · A syntax failure blocks rollout.

<!-- expect: deploy.yml -->
![Terminal output for ansible-08 · Validate the new role](screens/ansible-08.png)

## ansible-09 · Identify available tags

```bash
ansible-playbook deploy.yml --list-tags
```

**Check** · Find config and provision before filtering tasks.

<!-- expect: provision -->
![Terminal output for ansible-09 · Identify available tags](screens/ansible-09.png)

## ansible-10 · Review task ordering

```bash
ansible-playbook deploy.yml --list-tasks
```

**Check** · Validation must run before file creation.

<!-- expect: Guard service port -->
![Terminal output for ansible-10 · Review task ordering](screens/ansible-10.png)

## ansible-11 · Create just the canary directory

```bash
ansible-playbook deploy.yml -l web1 -t provision | tail -4
```

**Check** · Only web1 should change.

<!-- expect: changed=1 -->
![Terminal output for ansible-11 · Create just the canary directory](screens/ansible-11.png)

## ansible-12 · Preview a rendered template

```bash
ansible-playbook deploy.yml -l web1 -t config --check --diff | tail -20
```

**Check** · Look for the edge port in the proposed file.

<!-- expect: 8080 -->
![Terminal output for ansible-12 · Preview a rendered template](screens/ansible-12.png)

## ansible-13 · Verify the preview left no file

```bash
test ! -e state/web1/app.conf && echo 'preview clean'
```

**Check** · A dry run must not publish the configuration.

<!-- expect: preview clean -->
![Terminal output for ansible-13 · Verify the preview left no file](screens/ansible-13.png)

## ansible-14 · Deploy one canary

```bash
ansible-playbook deploy.yml -l web1 | tail -10
```

**Check** · The handler writes a marker instead of restarting a live service.

<!-- expect: Mark reload -->
![Terminal output for ansible-14 · Deploy one canary](screens/ansible-14.png)

## ansible-15 · Audit the file owner permissions

```bash
stat -c '%a %n' state/web1{,/app.conf}
```

**Check** · The directory is private and the file is owner-only.

<!-- expect: 600 -->
![Terminal output for ansible-15 · Audit the file owner permissions](screens/ansible-15.png)

## ansible-16 · Complete the serial deployment

```bash
ansible-playbook deploy.yml | tail -6
```

**Check** · All three should have failed=0.

<!-- expect: jobs1 -->
![Terminal output for ansible-16 · Complete the serial deployment](screens/ansible-16.png)

## ansible-17 · Compare the two tiers

```bash
grep port state/*/app.conf
```

**Check** · Worker uses 8000 and edge uses 8080.

<!-- expect: 8000 -->
![Terminal output for ansible-17 · Compare the two tiers](screens/ansible-17.png)

## ansible-18 · Prove idempotence

```bash
ansible-playbook deploy.yml > recap
grep -c 'changed=0 .*failed=0' recap | grep -x 3
```

**Check** · Every host is unchanged.

<!-- expect: ^3$ -->
![Terminal output for ansible-18 · Prove idempotence](screens/ansible-18.png)

## ansible-19 · Detect a bad service port

```bash
if ansible-playbook deploy.yml -l web1 -e app_port=70000 > bad; then exit 1; fi
grep 'failed=1' bad
```

**Check** · The guard should reject the override.

<!-- expect: failed=1 -->
![Terminal output for ansible-19 · Detect a bad service port](screens/ansible-19.png)

## ansible-20 · Verify failure containment

```bash
grep '^port=8080$' state/web1/app.conf
```

**Check** · The valid port survived the failed play.

<!-- expect: 8080 -->
![Terminal output for ansible-20 · Verify failure containment](screens/ansible-20.png)

## ansible-21 · Simulate out-of-band drift

```bash
echo 'port=8081' > state/web2/app.conf
cat state/web2/app.conf
```

**Check** · One node now has an unapproved value.

<!-- expect: 8081 -->
![Terminal output for ansible-21 · Simulate out-of-band drift](screens/ansible-21.png)

## ansible-22 · Locate drift without applying a fix

```bash
ansible-playbook deploy.yml --check --diff -l web2 | tail -20
```

**Check** · Review the removed line in the diff.

<!-- expect: 8081 -->
![Terminal output for ansible-22 · Locate drift without applying a fix](screens/ansible-22.png)

## ansible-23 · Repair only the affected node

```bash
ansible-playbook deploy.yml -l web2 -t config | tail -5
```

**Check** · Confirm the template task changed web2.

<!-- expect: failed=0 -->
![Terminal output for ansible-23 · Repair only the affected node](screens/ansible-23.png)

## ansible-24 · Test an emergency release

```bash
ansible-playbook deploy.yml -l web1 -e release=green | tail -5
cat state/web1/last_reload
```

**Check** · The canary handler records green.

<!-- expect: green -->
![Terminal output for ansible-24 · Test an emergency release](screens/ansible-24.png)

## ansible-25 · Prove rollout isolation

```bash
grep release state/*/app.conf
```

**Check** · Only web1 should show green.

<!-- expect: jobs1/app.conf:release=blue -->
![Terminal output for ansible-25 · Prove rollout isolation](screens/ansible-25.png)

## ansible-26 · Roll back to declared defaults

```bash
ansible-playbook deploy.yml -l web1 | tail -4
cat state/web1/last_reload
```

**Check** · The release and marker return to blue.

<!-- expect: blue -->
![Terminal output for ansible-26 · Roll back to declared defaults](screens/ansible-26.png)

## ansible-27 · Create an encrypted sample variable

```bash
umask 077
openssl rand -hex 32 > vault.key
ansible-vault encrypt_string --vault-password-file vault.key --name sample 'training-only' > secret.yml
head -2 secret.yml
```

**Check** · Only dummy input belongs here. Keep the key outside real repositories.

<!-- expect: ANSIBLE_VAULT -->
![Terminal output for ansible-27 · Create an encrypted sample variable](screens/ansible-27.png)

## ansible-28 · Verify decryption without exposing a value

```bash
ansible web1 -m assert -a "that=\"sample == 'training-only'\"" -e @secret.yml --vault-password-file vault.key > vault-test
grep -q 'All assertions passed' vault-test && echo 'sample verified'
```

**Check** · Only a pass message should appear.

<!-- expect: sample verified -->
![Terminal output for ansible-28 · Verify decryption without exposing a value](screens/ansible-28.png)

## ansible-29 · Export the rollout evidence

```bash
sha256sum state/*/app.conf > checksums
sha256sum -c checksums
```

**Check** · Save checksums separately from keys.

<!-- expect: web2/app.conf: OK -->
![Terminal output for ansible-29 · Export the rollout evidence](screens/ansible-29.png)

## ansible-30 · Close the change record

```bash
ansible-playbook deploy.yml --check > final
grep 'changed=0 .*failed=0' final
test "$(grep -c 'changed=0 .*failed=0' final)" = 3
```

**Check** · All three aliases must be stable before closure.

<!-- expect: jobs1 -->
![Terminal output for ansible-30 · Close the change record](screens/ansible-30.png)

## Finish

```bash
rm -f -- vault.key secret.yml
```
