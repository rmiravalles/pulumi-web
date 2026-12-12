# Stack configuration

Stack configuration allows you to define settings and secrets specific to a stack.

There are three mechanisms you can use to manage configuration across stacks:

- **Local stack configuration**: Values that are specific to a particular stack.
- **Project-wide configuration**: Values that apply to all stacks within a project.
- **Pulumi ESC**: ESC stands for Environments, Secrets, and Configurations. This mechanism allows you to manage configuration and secrets across different environments in a secure and consistent manner.

## Local stack configuration

Local stack configuration is specific to a particular stack and is stored in stack files within the project's directory. These files are typically named `Pulumi.<stack-name>.yaml` and contain the configuration values for that stack.

A project structure with several local stack configuration files might look like this:

```
my-project/
├── Pulumi.dev.yaml
├── Pulumi.staging.yaml
├── Pulumi.prod.yaml
└── Pulumi.yaml
```

### Using the Pulumi CLI to manage stack configuration

You can set configuration values using the `pulumi config` command:

```bash
pulumi config set azure-native:location westeurope
pulumi config set mysecret --secret mysecretvalue
```

To view the configuration for the current stack, use:

```bash
pulumi config
```
To view the value of a specific configuration key, use:

```bash
pulumi config get azure-native:location
pulumi config get mysecret --secret
```

### Code example

Here is an example of how you might access stack configuration values in your Pulumi program:

```python
import pulumi
import pulumi_azure_native as azure

# Config object. Entry point to read any config value in Pulumi
# Create one instance at the top of the program to be used throughout
config = pulumi.Config()

# Read config values using standard methods
# If the vmSize isn't present in the config file, Pulumi will throw
# an error, since it's required
# Use this for values that must be present for the program to work
vmSize = config.require("vmSize")

# This will tell Pulumi that the return value is sensitive
# The value won't be printed in the logs nor stored in plain text in state files
vmPassword = config.require_secret("vmPassword")

# The get method won't return an error if the key is missing
# We can pair it with the "or" operator to supply a fall back value
region = config.get("region") or "EastUS"
```

## Project-wide configuration

Project-wide configuration applies to all stacks within a project and is stored in the `Pulumi.yaml` file at the root of the project. This allows you to define configuration values that are common across all stacks, reducing duplication and ensuring consistency.

Project-wide configuration is defined under the `config` section of the `Pulumi.yaml` file. For example:

```yaml
name: my-project
runtime: python
config:
  azure-native:location:
      type: string
      description: The Azure location to use
      default: WestEurope
```

Project-level config items include schema definitions with `type`, `default`, and `description`.

Stack-specific configuration overrides project-wide configuration for a particular stack. This means that if a configuration key is defined both at the project level and the stack level, the stack-level value will take precedence.

> **Project-level configuration DOES NOT SUPPORT SECRETS**. Use it only for plain-text values.


## Pulumi ESC

Pulumi ESC (Environments, Secrets, and Configurations) allows you to manage configuration and secrets across different environments in a secure and consistent manner. It provides a centralized way to handle environment-specific settings and sensitive information, ensuring that your infrastructure code remains portable and secure.

Pulumi ESC allows you to pull configuration and secret values from a variety of external sources, such as Azure Key Vault, AWS Secrets Manager, and HashiCorp Vault.


