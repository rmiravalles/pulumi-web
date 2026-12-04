# What Is Infrastructure As Code?

Infrastructure as code (IaC) is a way to define and manage infrastructure
using code or configuration files. Instead of setting up resources one by one
in a cloud console, you describe what you need in files that can be shared,
reviewed, and stored in version control.

Infrastructure can include networks, storage accounts, databases, virtual
machines, and serverless functions. An IaC tool uses the definitions to
create and manage these resources through a provider's APIs.

## Why use infrastructure as code?

- **Repeatability:** Use the same definitions to create similar development,
  test, and production environments, with configuration for their differences.
- **Review and history:** Track changes in version control and review them
  before applying them, just as you would application code.
- **Consistency:** Reduce manual steps and the configuration differences that
  can build up between environments.
- **Automation:** Test infrastructure definitions and include deployments in
  a continuous delivery workflow.

IaC helps reduce mistakes, but it does not guarantee a safe deployment.
Changes still need testing, appropriate access controls, and careful review.

## How does it work?

A common workflow starts with a description of the resources and their desired
configuration. The IaC tool compares that description with its recorded state,
then shows a preview of proposed changes. After review, it calls the provider
to create, update, replace, or delete resources as needed.

Changes made outside the IaC workflow can cause **drift**: the actual
infrastructure may no longer match the recorded or intended configuration.
Tools can refresh or inspect deployed resources to help identify drift before
reconciling it. Reapplying unchanged definitions is intended to leave
unchanged resources alone, although external changes and provider behavior can
affect the result.

## Declarative and imperative approaches

With a **declarative** approach, you describe the result you want, such as a
storage account with particular settings, and the tool determines how to
reach it. An **imperative** approach spells out the operations to perform,
such as calling commands to create and configure that account.

Tools such as Pulumi, Terraform, and Azure Bicep support declarative resource
management. Pulumi also lets you use general-purpose programming languages to
organize those resource definitions.

## IaC in this project

This website uses a Pulumi program written in Python to define its Azure
resources, including the static website and its feedback service. The
program can be reviewed and versioned alongside the site. A Pulumi preview
shows proposed infrastructure changes before an update is applied.

Continue with [What Is Pulumi](what-is-pulumi.html), or read more in
[Pulumi's infrastructure as code guide](https://www.pulumi.com/topics/infrastructure-as-code/)
and [Microsoft's introduction to infrastructure as code](https://learn.microsoft.com/en-us/devops/deliver/what-is-infrastructure-as-code).
