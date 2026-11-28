# Stacks

A Pulumi **stack** is an isolated, independently configurable instance of a project. You can run the same program in different stacks, such as development and production.

## Why use more than one?

Each stack has its own configuration and state. That separation lets you change or test one environment without sharing its resource state with another. The selected stack determines where Pulumi records the resources managed by an update.

```bash
pulumi stack select dev
pulumi preview
```

Stack configuration can include values such as an Azure region. Sensitive values should be stored as Pulumi secrets rather than ordinary configuration.

State is a record of what Pulumi manages, not a live inventory of every resource in your cloud account. Use `pulumi refresh` when you need Pulumi to reconcile state with changes made outside Pulumi, and review its effects carefully.

Return to [projects](projects.html) and [programs](programs.html) to see how the pieces fit together.

[Pulumi stacks documentation](https://www.pulumi.com/docs/iac/concepts/stacks/)
