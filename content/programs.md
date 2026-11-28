# Programs

A Pulumi **program** is the code that describes the infrastructure you want. It uses familiar programming languages and Pulumi packages to declare resources and the relationships between them.

## From code to infrastructure

In Python, a program can create resources by constructing provider resource classes. Pulumi evaluates the program, compares the desired resources with the selected stack's state, and proposes changes.

```python
import pulumi_azure_native as azure_native

group = azure_native.resources.ResourceGroup("example")
```

The logical name `example` identifies the resource in Pulumi. Its actual Azure name may differ. Resource outputs can become inputs to other resources, allowing Pulumi to track dependencies.

Use `pulumi preview` to inspect proposed changes before applying them. A preview is not a deployment; `pulumi up` performs the update after confirmation.

See how a [project](projects.html) organizes the program and how [stacks](stacks.html) separate its deployments.

[Pulumi programs documentation](https://www.pulumi.com/docs/iac/concepts/programs/)
