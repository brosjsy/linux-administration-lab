# Terraform · manage infrastructure changes on Linux

[All engineering labs](README.md) · [Migration runbooks](migrations.md)

Model a two-node service with Terraform’s built-in terraform_data resource. Plan, apply, inspect, import state information into a report and rehearse a safe rebuild. These resources live in local state and provision no cloud machines.

**Requirements** · Terraform 1.10.5, jq, Bash. Use a fresh private working directory. Plans and state may include secrets in real projects. No credentials or external providers are needed.

## Prepare

Start a fresh Bash session in a disposable Ubuntu VM. Follow the [common setup](README.md#run-a-lab) before running these commands. Stay in this shell and work in order.

```bash
umask 077
cat > main.tf <<'EOF'
terraform {
  required_version = ">= 1.6"
}
variable "nodes" {
  type = set(string)
  default = ["app1", "app2"]
  validation {
    condition = length(var.nodes) >= 1
    error_message = "Keep one node."
  }
}
variable "release" {
  type = string
  default = "blue"
}
resource "terraform_data" "node" {
  for_each = var.nodes
  input = { host = each.key, build = var.release }
}
output "pool" {
  value = { for key, value in terraform_data.node : key => value.output }
}
EOF
printf '*.tfstate*\n.terraform/\n*.plan\n' > .gitignore
```

## terraform-01 · Check the toolchain

```bash
terraform version -json | jq -r .terraform_version
```

**Check** · Confirm the version satisfies the project.

<!-- expect: ^[1-9] -->
![Terminal output for terraform-01 · Check the toolchain](screens/terraform-01.png)

## terraform-02 · Format the proposed HCL

```bash
terraform fmt; terraform fmt -check && echo formatted
```

**Check** · The formatting check should now be quiet.

<!-- expect: formatted -->
![Terminal output for terraform-02 · Format the proposed HCL](screens/terraform-02.png)

## terraform-03 · Initialize local state

```bash
terraform init -input=false -no-color | tail -10
```

**Check** · No cloud backend is configured.

<!-- expect: initialized -->
![Terminal output for terraform-03 · Initialize local state](screens/terraform-03.png)

## terraform-04 · Verify provider scope

```bash
terraform providers
```

**Check** · Only the built-in provider should appear.

<!-- expect: builtin/terraform -->
![Terminal output for terraform-04 · Verify provider scope](screens/terraform-04.png)

## terraform-05 · Validate the module

```bash
terraform validate -json | jq -e .valid
```

**Check** · A syntax failure blocks planning.

<!-- expect: true -->
![Terminal output for terraform-05 · Validate the module](screens/terraform-05.png)

## terraform-06 · Save a plan for review

```bash
terraform plan -out=first.plan -no-color | grep 'Plan:'
```

**Check** · Two resources are proposed.

<!-- expect: 2 to add -->
![Terminal output for terraform-06 · Save a plan for review](screens/terraform-06.png)

## terraform-07 · Review planned actions as JSON

```bash
terraform show -json first.plan | jq -r '.resource_changes[] | [.address,.change.actions[]] | join(" ")'
```

**Check** · Review both keys before approval.

<!-- expect: create -->
![Terminal output for terraform-07 · Review planned actions as JSON](screens/terraform-07.png)

## terraform-08 · Apply exactly the saved change

```bash
terraform apply -no-color first.plan | grep 'Apply complete'
```

**Check** · No existing resources are removed.

<!-- expect: 2 added -->
![Terminal output for terraform-08 · Apply exactly the saved change](screens/terraform-08.png)

## terraform-09 · Inventory tracked objects

```bash
terraform state list
```

**Check** · Find both application nodes.

<!-- expect: app2 -->
![Terminal output for terraform-09 · Inventory tracked objects](screens/terraform-09.png)

## terraform-10 · Inspect one resource

```bash
terraform state show -no-color 'terraform_data.node["app1"]'
```

**Check** · Compare its release to the intended one.

<!-- expect: blue -->
![Terminal output for terraform-10 · Inspect one resource](screens/terraform-10.png)

## terraform-11 · Export a machine-readable inventory

```bash
terraform output -json pool | jq -r 'keys[]' > inventory; cat inventory
```

**Check** · The list should be usable for the next deployment.

<!-- expect: app1 -->
![Terminal output for terraform-11 · Export a machine-readable inventory](screens/terraform-11.png)

## terraform-12 · Prove a second plan is clean

```bash
terraform plan -detailed-exitcode -no-color | grep 'No changes'
```

**Check** · A change exit status of two would fail this check.

<!-- expect: No changes -->
![Terminal output for terraform-12 · Prove a second plan is clean](screens/terraform-12.png)

## terraform-13 · Test a bad scale request

```bash
if terraform plan -var='nodes=[]' -no-color > bad 2>&1; then exit 1; fi; grep 'Keep one' bad
```

**Check** · Validation must reject an empty pool.

<!-- expect: Keep one -->
![Terminal output for terraform-13 · Test a bad scale request](screens/terraform-13.png)

## terraform-14 · Prepare a scale-out

```bash
echo 'nodes = ["app1","app2","app3"]' > size.auto.tfvars; terraform plan -out=grow.plan -no-color | grep 'Plan:'
```

**Check** · Only one new key should be planned.

<!-- expect: 1 to add -->
![Terminal output for terraform-14 · Prepare a scale-out](screens/terraform-14.png)

## terraform-15 · Check that no deletion is planned

```bash
terraform show -json grow.plan | jq -e 'all(.resource_changes[]; (.change.actions | index("delete"))==null)'
```

**Check** · Stop if any existing node is slated for removal.

<!-- expect: true -->
![Terminal output for terraform-15 · Check that no deletion is planned](screens/terraform-15.png)

## terraform-16 · Apply the scale-out

```bash
terraform apply -no-color grow.plan | grep 'Apply complete'
```

**Check** · Only app3 should be new.

<!-- expect: 1 added -->
![Terminal output for terraform-16 · Apply the scale-out](screens/terraform-16.png)

## terraform-17 · Capture a private state snapshot

```bash
terraform state pull > baseline.tfstate; chmod 600 baseline.tfstate; jq '.serial' baseline.tfstate
```

**Check** · Record the serial without exposing full state.

<!-- expect: [0-9] -->
![Terminal output for terraform-17 · Capture a private state snapshot](screens/terraform-17.png)

## terraform-18 · Draft an in-place release

```bash
echo 'release = "green"' > color.auto.tfvars; terraform plan -out=color.plan -no-color | grep 'Plan:'
```

**Check** · The three resources should change in place.

<!-- expect: 3 to change -->
![Terminal output for terraform-18 · Draft an in-place release](screens/terraform-18.png)

## terraform-19 · Review old and new values

```bash
terraform show -json color.plan | jq -r '.resource_changes[] | [.change.before.input.build,.change.after.input.build] | join(" -> ")'
```

**Check** · All transitions must agree.

<!-- expect: blue -> green -->
![Terminal output for terraform-19 · Review old and new values](screens/terraform-19.png)

## terraform-20 · Deploy the new release

```bash
terraform apply -no-color color.plan | grep 'Apply complete'
```

**Check** · Confirm updates without replacement.

<!-- expect: 3 changed -->
![Terminal output for terraform-20 · Deploy the new release](screens/terraform-20.png)

## terraform-21 · Check the deployed pool

```bash
terraform output -json pool | jq -e 'all(.[]; .build=="green")'
```

**Check** · Every node should run green.

<!-- expect: true -->
![Terminal output for terraform-21 · Check the deployed pool](screens/terraform-21.png)

## terraform-22 · Plan replacement of one broken node

```bash
terraform plan -replace='terraform_data.node["app2"]' -out=repair.plan -no-color | grep 'Plan:'
```

**Check** · Exactly one resource will be replaced.

<!-- expect: 1 to destroy -->
![Terminal output for terraform-22 · Plan replacement of one broken node](screens/terraform-22.png)

## terraform-23 · Restrict the repair scope

```bash
terraform show -json repair.plan | jq -r '.resource_changes[] | select(.change.actions|index("delete")) | .address'
```

**Check** · Only app2 can be removed in this repair.

<!-- expect: app2 -->
![Terminal output for terraform-23 · Restrict the repair scope](screens/terraform-23.png)

## terraform-24 · Apply the approved rebuild

```bash
terraform apply -no-color repair.plan | grep 'Apply complete'
```

**Check** · One node was rebuilt.

<!-- expect: 1 destroyed -->
![Terminal output for terraform-24 · Apply the approved rebuild](screens/terraform-24.png)

## terraform-25 · Verify state advanced

```bash
terraform state pull > current.tfstate; jq -s -e '.[0].serial < .[1].serial and .[0].lineage==.[1].lineage' baseline.tfstate current.tfstate
```

**Check** · Compare serials only within the same lineage.

<!-- expect: true -->
![Terminal output for terraform-25 · Verify state advanced](screens/terraform-25.png)

## terraform-26 · Stage a rollback from configuration

```bash
echo 'release = "blue"' > color.auto.tfvars; terraform plan -out=back.plan -no-color | grep 'Plan:'
```

**Check** · Use a forward plan for rollback.

<!-- expect: 3 to change -->
![Terminal output for terraform-26 · Stage a rollback from configuration](screens/terraform-26.png)

## terraform-27 · Validate the rolled-back pool

```bash
terraform apply -no-color back.plan > log; terraform output -json pool | jq -e 'all(.[]; .build=="blue")'
```

**Check** · Confirm blue service configuration.

<!-- expect: true -->
![Terminal output for terraform-27 · Validate the rolled-back pool](screens/terraform-27.png)

## terraform-28 · Inventory ignored local files

```bash
cat .gitignore; stat -c '%a %n' baseline.tfstate
```

**Check** · Exclude plans and state from version control.

<!-- expect: 600 baseline -->
![Terminal output for terraform-28 · Inventory ignored local files](screens/terraform-28.png)

## terraform-29 · Review end-of-lab teardown

```bash
terraform plan -destroy -out=end.plan -no-color | grep 'Plan:'
```

**Check** · The working directory must contain only these three practice resources.

<!-- expect: 3 to destroy -->
![Terminal output for terraform-29 · Review end-of-lab teardown](screens/terraform-29.png)

## terraform-30 · Remove the local model

```bash
terraform apply -no-color end.plan | grep 'Apply complete'; test -z "$(terraform state list)" && echo 'empty inventory'
```

**Check** · Verify no tracked resources remain.

<!-- expect: empty inventory -->
![Terminal output for terraform-30 · Remove the local model](screens/terraform-30.png)
