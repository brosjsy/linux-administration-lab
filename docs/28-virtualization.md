# 28. Triage a VM and automate first boot

[20 workplace tasks with solutions and screenshots](../workplace/cases/28.md) · [All 620 tasks](../workplace/README.md)

**Ticket** | A newly provisioned VM is missing its inventory record. Decide whether the fault is on the hypervisor, in guest provisioning or in the service itself.

## Check the hypervisor

Use a Linux workstation with the libvirt client and its [test driver](https://libvirt.org/drvtest.html). These commands query a simulated host without changing a real guest.

```bash
virsh -c test:///default list --all
virsh -c test:///default dominfo test
virsh -c test:///default domblklist test
virsh -c test:///default domiflist test
virsh -c test:///default net-list --all
```

Identify the guest state, disk source, network and MAC address. The test driver cannot prove KVM acceleration. On an authorized KVM lab host run `virt-host-validate qemu` and `virsh -r -c qemu:///system list --all`. Check `ls -l /dev/kvm` and `lsmod | grep kvm`. A nested VirtualBox guest may lack hardware acceleration. Diagnose that on the host before changing the guest.

## Provision a separate Ubuntu guest

Use [Multipass and cloud-init](https://documentation.ubuntu.com/multipass/latest/how-to-guides/manage-instances/launch-customized-instances-with-multipass-and-cloud-init/) on a virtualization-capable workstation. This is a separate exercise from the simulated libvirt host. Start from the repository root. Check `multipass list` first and use a unique name. Only clean up a VM you created.

```bash
multipass launch 24.04 --name ops-inventory --cloud-init lab/ops/cloud-config.yaml
multipass exec ops-inventory -- cloud-init status --wait
multipass exec ops-inventory -- cat /etc/linux-lab-role
multipass exec ops-inventory -- systemctl is-enabled linux-lab-inventory
multipass exec ops-inventory -- sudo journalctl -b -u linux-lab-inventory --no-pager
multipass restart ops-inventory
multipass exec ops-inventory -- sudo journalctl -b -u linux-lab-inventory --no-pager
```

Look for `inventory-node` and the kernel release on both boots. A successful oneshot service can be inactive after exit. Check `systemctl show linux-lab-inventory -p Result -p ExecMainStatus` inside the guest. If the file is absent, inspect `/var/log/cloud-init-output.log`. If present, inspect the unit and journal before trying a restart.

Clean up this guest with `multipass delete --purge ops-inventory` after saving evidence. Explain where the [cloud configuration](../lab/ops/cloud-config.yaml) could be reused on a cloud VM and which networking, identity and cost controls would need separate review.
