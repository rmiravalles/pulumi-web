# Stacks

A Pulumi **stack** is an isolated, independently configurable instance of a project. You can run the same program in different stacks, such as development and production. A project can have as many stacks as needed.

> A project contains a program, and that program is deployed as one or more stacks

## Why use more than one?

Each stack has its own configuration and state. That separation lets you change or test one environment without sharing its resource state with another. The selected stack determines where Pulumi records the resources managed by an update.

```bash
pulumi stack select dev
pulumi preview
```

Stack configuration can include values such as an Azure region. Sensitive values should be stored as Pulumi secrets rather than ordinary configuration.

State is a record of what Pulumi manages, not a live inventory of every resource in your cloud account. Use `pulumi refresh` when you need Pulumi to reconcile state with changes made outside Pulumi, and review its effects carefully.

> The stack combined with the program forms the desired state.

## Working with stacks

To create a new stack, use the `pulumi stack init` command:

```bash
pulumi stack init dev
```

You can list all stacks in your project with:

```bash
pulumi stack ls
```

You can also select a stack to work with using:

```bash
pulumi stack select dev
```

All the subsequent Pulumi commands you run will operate on the selected stack until you switch to a different one.

To view the details of the currently selected stack, use:

```bash
pulumi stack
```

This will display information about the currently selected stack, including its configuration and the resources it manages.

You can also remove a stack when it is no longer needed using:

```bash
pulumi stack rm dev
```

When you run the `pulumi up` command, Pulumi will compare the desired state defined by your program and the configuration of the selected stack with the current state (the state file)recorded in the stack. It will then create, update, or delete resources as necessary to reconcile the differences.


Return to [projects](projects.html) and [programs](programs.html) to see how the pieces fit together. For more information on managing stack-specific settings and secrets, refer to the [Pulumi stack configuration documentation](../deeper-dive/stack-configuration.html).

[Pulumi stacks documentation](https://www.pulumi.com/docs/iac/concepts/stacks/)
