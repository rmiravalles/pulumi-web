# Projects

A Pulumi **project** is the home for an infrastructure application. It gives the application a name and tells Pulumi which language runtime to use. The project is identified by its `Pulumi.yaml` file. Any directory containing a `Pulumi.yaml` file is considered a Pulumi project.

A new Pulumi project can be created using the `pulumi new` command, which generates the `Pulumi.yaml` file and sets up the project structure based on a chosen template.

## What belongs in a project?

A project usually contains the Pulumi program, its dependencies, and configuration files for one or more stacks. The `Pulumi.yaml` file defines the project and its settings.

### Anatomy of the Pulumi.yaml file

The `Pulumi.yaml` file contains metadata about the project, such as its name, description, and the runtime to use for the Pulumi program. Optionally, it can also contain default configuration values that apply to all stacks within the project.

```yaml
name: pulumi-web
description: A Pulumi learning journey hosted on Azure
runtime:
  name: python
  options:
    virtualenv: venv
template:
  description: A template for the Pulumi web project
  config:
    azure-native:location:
      description: The location for Azure resources
      default: westeurope
```

The project is the common definition; each stack provides a separate instance of it, with its own configuration. A team might use the same project for development and production without mixing their state.

## Keep exploring

Next, look at [programs](programs.html) to see how resources are described, and [stacks](stacks.html) to see how instances are managed.

[Pulumi projects documentation](https://www.pulumi.com/docs/iac/concepts/projects/)
