# Programs

A Pulumi **program** is the code that describes the infrastructure you want. It uses familiar programming languages and Pulumi packages to declare resources and the relationships between them. The program is the source of truth of your desired infrastructure.

The Pulumi program can be a single file or a collection of files that together define the desired infrastructure.

## The Pulumi SDK

The Pulumi SDK provides the core functionality for defining and managing cloud resources. It includes the base classes for resources, input and output types, and utilities for handling dependencies and configuration. Language-specific Pulumi packages, such as `pulumi_azure_native` for Azure, build on top of the SDK to offer resource definitions for specific cloud providers.

## From code to infrastructure

In Python, a program can create resources by constructing provider resource classes. Pulumi evaluates the program, compares the desired resources with the selected stack's state, and proposes changes.

```python
import pulumi_azure_native as azure_native

group = azure_native.resources.ResourceGroup("my-rg")
```

The logical name `my-rg` identifies the resource in Pulumi. Its actual Azure name may differ. Resource outputs can become inputs to other resources, allowing Pulumi to track dependencies.

Use `pulumi preview` to inspect proposed changes before applying them. A preview is not a deployment; `pulumi up` performs the update after confirmation.

> Under the hood, Pulumi evaluates your program, builds a dependency graph from the resources you declared, and calls cloud providers APIs to create, update or delete resources as needed to reach the desired state.

See how a [project](projects.html) organizes the program and how [stacks](stacks.html) separate its deployments.

[Pulumi programs documentation](https://www.pulumi.com/docs/iac/concepts/programs/)
