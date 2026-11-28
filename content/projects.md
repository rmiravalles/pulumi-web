# Projects

A Pulumi **project** is the home for an infrastructure application. It gives the application a name and tells Pulumi which language runtime to use. The project is identified by its `Pulumi.yaml` file.

## What belongs in a project?

A project usually contains the Pulumi program, its dependencies, and configuration files for one or more stacks. For example, this website's project contains a Python program that describes its Azure resources.

```yaml
name: pulumi-web
runtime: python
```

The project is the common definition; each stack provides a separate instance of it. A team might use the same project for development and production without mixing their state.

## Keep exploring

Next, look at [programs](programs.html) to see how resources are described, and [stacks](stacks.html) to see how instances are managed.

[Pulumi projects documentation](https://www.pulumi.com/docs/iac/concepts/projects/)
