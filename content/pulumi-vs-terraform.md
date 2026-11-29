# Pulumi vs Terraform

Pulumi and Terraform both provision and manage cloud infrastructure from
version-controlled definitions. Their main difference is how you express
those definitions: Terraform uses HashiCorp Configuration Language (HCL),
while Pulumi supports general-purpose programming languages as well as YAML
and HCL.

## At a glance

| Area | Pulumi | Terraform |
| --- | --- | --- |
| Authoring | TypeScript, Python, Go, C#, Java, YAML, and HCL | HCL |
| Programming abstractions | General-purpose languages provide native loops, conditionals, functions, classes, packages, and IDE tooling | HCL provides configuration-oriented expressions and reusable modules |
| Providers | Pulumi Registry providers, including native providers, plus the ability to adapt Terraform providers | Providers from the Terraform Registry |
| Testing | Use each language's test frameworks for unit tests and integration tests | Use `terraform test` and HCL test files; integration testing can use external tools |
| State and secrets | Pulumi Cloud manages state, or use a DIY backend; secret values are encrypted in state by default | Local state by default, with remote backend options; encryption depends on the selected backend |
| Automation | CLI, Pulumi Cloud Deployments, and the Automation API for driving Pulumi from another program | CLI and remote runs through HCP Terraform or Terraform Enterprise |

Both tools have broad provider ecosystems and support plans before changes are
applied. The right choice depends on your team's language preferences,
existing workflows, and platform needs.

## Where Pulumi is different

### Use the languages and tools your team already knows

Pulumi programs can use the same programming languages as application code.
That gives infrastructure authors access to familiar package managers,
testing libraries, IDE autocomplete and refactoring, and the abstractions of
those languages. Terraform's HCL is purpose-built for configuration and has
its own expressions and module system; it is not a general-purpose language.

Pulumi also supports HCL, so teams can use existing `.tf` configuration with
Pulumi's engine rather than rewriting everything up front.

### Build platforms with the Automation API

Pulumi's [Automation API](https://www.pulumi.com/docs/iac/concepts/automation-api/)
lets an application or service create and manage Pulumi stacks through a
programmatic SDK, without shelling out to the Pulumi CLI. This is useful for
internal developer platforms, self-service infrastructure, and temporary
environments created for pull requests. Terraform can be driven through its
CLI and related tooling, but does not offer an equivalent embeddable engine
SDK.

### Share components across languages

[Component Resources](https://www.pulumi.com/docs/iac/concepts/components/)
let teams package a higher-level infrastructure abstraction. With
[Pulumi Packages](https://www.pulumi.com/docs/iac/concepts/packages/), a
component authored in one supported language can be consumed from another.
Terraform modules are a useful way to organize and reuse HCL configurations,
but they remain Terraform modules.

### Use Terraform providers and modules when needed

Pulumi can adapt Terraform providers, making providers from the Terraform
ecosystem available to Pulumi programs. Pulumi can also consume existing
Terraform modules. This lets teams use Pulumi without giving up those
investments.

### Treat secrets and policies as part of the workflow

Pulumi marks secret values so they are encrypted in state by default, and
secret status propagates to values derived from secrets. Pulumi Policies can
be written in Python, TypeScript, or Open Policy Agent Rego and evaluated
against infrastructure changes. Terraform also supports sensitive values,
policy tools, and managed services; the available protections depend on its
backend and platform configuration.

### Adopt Pulumi Cloud without replacing Terraform

Pulumi Cloud can act as a remote state backend for Terraform and OpenTofu.
Teams can continue using their existing Terraform CLI workflow while using
Pulumi Cloud for managed state, locking, access controls, and a shared view
of resources. See
[Pulumi Cloud as a Terraform backend](https://www.pulumi.com/docs/integrations/terraform/state-backend/).

## Learn more

See the official
[Pulumi and Terraform comparison](https://www.pulumi.com/docs/iac/comparisons/terraform/)
for a deeper feature comparison and adoption options, or start with
[What Is Pulumi](what-is-pulumi.html).
