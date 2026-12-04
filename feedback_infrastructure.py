"""Pulumi component for the protected feedback Function and its storage."""

import hashlib
import uuid
from typing import Optional

import pulumi
import pulumi_azure_native as azure_native


class FeedbackService(pulumi.ComponentResource):
    def __init__(
        self,
        name: str,
        resource_group_name: pulumi.Input[str],
        location: pulumi.Input[str],
        opts: Optional[pulumi.ResourceOptions] = None,
    ) -> None:
        super().__init__("pulumiweb:feedback:FeedbackService", name, {}, opts)
        child_opts = pulumi.ResourceOptions(parent=self)

        function_storage = azure_native.storage.StorageAccount(
            f"{name}-function-storage",
            resource_group_name=resource_group_name,
            account_name=self._storage_account_name(name, "function"),
            location=location,
            kind="StorageV2",
            sku={"name": "Standard_LRS"},
            minimum_tls_version="TLS1_2",
            enable_https_traffic_only=True,
            allow_blob_public_access=False,
            allow_shared_key_access=False,
            opts=child_opts,
        )
        deployment_container = azure_native.storage.BlobContainer(
            f"{name}-deployment-container",
            resource_group_name=resource_group_name,
            account_name=function_storage.name,
            container_name="function-deployment",
            opts=child_opts,
        )

        feedback_storage = azure_native.storage.StorageAccount(
            f"{name}-data-storage",
            resource_group_name=resource_group_name,
            account_name=self._storage_account_name(name, "feedback"),
            location=location,
            kind="StorageV2",
            sku={"name": "Standard_LRS"},
            minimum_tls_version="TLS1_2",
            enable_https_traffic_only=True,
            allow_blob_public_access=False,
            allow_shared_key_access=False,
            opts=child_opts,
        )
        azure_native.storage.Table(
            f"{name}-table",
            resource_group_name=resource_group_name,
            account_name=feedback_storage.name,
            table_name="Feedback",
            opts=child_opts,
        )
        azure_native.storage.Queue(
            f"{name}-queue",
            resource_group_name=resource_group_name,
            account_name=function_storage.name,
            queue_name="feedback",
            opts=child_opts,
        )
        azure_native.storage.Queue(
            f"{name}-poison-queue",
            resource_group_name=resource_group_name,
            account_name=function_storage.name,
            queue_name="feedback-poison",
            opts=child_opts,
        )

        monitoring_workspace = azure_native.operationalinsights.Workspace(
            f"{name}-monitoring-workspace",
            resource_group_name=resource_group_name,
            location=location,
            retention_in_days=30,
            sku={"name": "PerGB2018"},
            opts=child_opts,
        )
        application_insights = azure_native.applicationinsights.Component(
            f"{name}-application-insights",
            resource_group_name=resource_group_name,
            location=location,
            kind="web",
            application_type="web",
            workspace_resource_id=monitoring_workspace.id,
            retention_in_days=30,
            opts=child_opts,
        )

        function_plan = azure_native.web.AppServicePlan(
            f"{name}-function-plan",
            resource_group_name=resource_group_name,
            location=location,
            kind="functionapp",
            reserved=True,
            sku={"name": "FC1", "tier": "FlexConsumption"},
            opts=child_opts,
        )
        function_app = azure_native.web.WebApp(
            f"{name}-function-app",
            resource_group_name=resource_group_name,
            name=self._function_app_name(name),
            server_farm_id=function_plan.id,
            kind="functionapp,linux",
            reserved=True,
            https_only=True,
            identity=azure_native.web.ManagedServiceIdentityArgs(type="SystemAssigned"),
            function_app_config=azure_native.web.FunctionAppConfigArgs(
                runtime=azure_native.web.FunctionsRuntimeArgs(name="python", version="3.14"),
                scale_and_concurrency=azure_native.web.FunctionsScaleAndConcurrencyArgs(
                    maximum_instance_count=5,
                    instance_memory_mb=2048,
                ),
                deployment=azure_native.web.FunctionsDeploymentArgs(
                    storage=azure_native.web.FunctionsDeploymentStorageArgs(
                        type="blobContainer",
                        value=pulumi.Output.concat(
                            "https://",
                            function_storage.name,
                            ".blob.core.windows.net/",
                            deployment_container.name,
                        ),
                        authentication=azure_native.web.FunctionsDeploymentStorageAuthenticationArgs(
                            type="SystemAssignedIdentity"
                        ),
                    )
                ),
            ),
            site_config=azure_native.web.SiteConfigArgs(
                cors=azure_native.web.CorsSettingsArgs(allowed_origins=["*"]),
                app_settings=[
                    azure_native.web.NameValuePairArgs(
                        name="FUNCTIONS_EXTENSION_VERSION",
                        value="~4",
                    ),
                    azure_native.web.NameValuePairArgs(
                        name="AzureWebJobsStorage__accountName",
                        value=function_storage.name,
                    ),
                    azure_native.web.NameValuePairArgs(
                        name="AzureWebJobsStorage__credential",
                        value="managedidentity",
                    ),
                    azure_native.web.NameValuePairArgs(
                        name="QueueConnection__queueServiceUri",
                        value=pulumi.Output.concat(
                            "https://", function_storage.name, ".queue.core.windows.net"
                        ),
                    ),
                    azure_native.web.NameValuePairArgs(
                        name="QueueConnection__credential",
                        value="managedidentity",
                    ),
                    azure_native.web.NameValuePairArgs(
                        name="QUEUE_SERVICE_URI",
                        value=pulumi.Output.concat(
                            "https://", function_storage.name, ".queue.core.windows.net"
                        ),
                    ),
                    azure_native.web.NameValuePairArgs(
                        name="FEEDBACK_TABLE_SERVICE_URI",
                        value=feedback_storage.primary_endpoints.table,
                    ),
                    azure_native.web.NameValuePairArgs(
                        name="APPLICATIONINSIGHTS_CONNECTION_STRING",
                        value=application_insights.connection_string,
                    ),
                ],
                ftps_state="Disabled",
                min_tls_version="1.2",
            ),
            opts=child_opts,
        )

        client_config = azure_native.authorization.get_client_config_output()
        principal_id = function_app.identity.apply(self._require_principal_id)
        self._assign_storage_role(
            f"{name}-host-blob-owner",
            function_storage.id,
            "b7e6dc6d-f1e8-4753-8033-0f276bb0955b",
            client_config.subscription_id,
            principal_id,
            child_opts,
        )
        self._assign_storage_role(
            f"{name}-host-queue-contributor",
            function_storage.id,
            "974c5e8b-45b9-4653-ba55-5f855dd0fb88",
            client_config.subscription_id,
            principal_id,
            child_opts,
        )
        self._assign_storage_role(
            f"{name}-host-table-contributor",
            function_storage.id,
            "0a9a7e1f-b9d0-4cc4-a60d-0319b160aaa3",
            client_config.subscription_id,
            principal_id,
            child_opts,
        )
        self._assign_storage_role(
            f"{name}-feedback-table-contributor",
            feedback_storage.id,
            "0a9a7e1f-b9d0-4cc4-a60d-0319b160aaa3",
            client_config.subscription_id,
            principal_id,
            child_opts,
        )

        self.function_app_name = function_app.name
        self.analytics_connection_string = pulumi.Output.unsecret(application_insights.connection_string)
        self.host_storage_account_name = function_storage.name
        self.queue_endpoint = pulumi.Output.concat(
            "https://", function_storage.name, ".queue.core.windows.net"
        )
        self.table_endpoint = feedback_storage.primary_endpoints.table
        self.register_outputs(
            {
                "functionAppName": self.function_app_name,
                "analyticsConnectionString": self.analytics_connection_string,
                "hostStorageAccountName": self.host_storage_account_name,
                "queueEndpoint": self.queue_endpoint,
                "tableEndpoint": self.table_endpoint,
            }
        )

    @staticmethod
    def _require_principal_id(identity: azure_native.web.ManagedServiceIdentityResponse) -> str:
        if identity is None or identity.principal_id is None:
            raise ValueError("Function App system-assigned identity is missing.")
        return identity.principal_id

    @staticmethod
    def _assign_storage_role(
        name: str,
        scope: pulumi.Input[str],
        role_id: str,
        subscription_id: pulumi.Input[str],
        principal_id: pulumi.Input[str],
        opts: pulumi.ResourceOptions,
    ) -> None:
        assignment_name = str(
            uuid.uuid5(uuid.NAMESPACE_URL, f"{pulumi.get_project()}:{pulumi.get_stack()}:{name}")
        )
        azure_native.authorization.RoleAssignment(
            name,
            role_assignment_name=assignment_name,
            principal_id=principal_id,
            role_definition_id=pulumi.Output.concat(
                "/subscriptions/",
                subscription_id,
                "/providers/Microsoft.Authorization/roleDefinitions/",
                role_id,
            ),
            scope=scope,
            principal_type="ServicePrincipal",
            opts=opts,
        )

    @staticmethod
    def _unique_suffix(name: str, purpose: str) -> str:
        identity = f"{pulumi.get_project()}:{pulumi.get_stack()}:{name}:{purpose}"
        return hashlib.sha256(identity.encode("utf-8")).hexdigest()[:20]

    @classmethod
    def _storage_account_name(cls, name: str, purpose: str) -> str:
        return f"pweb{cls._unique_suffix(name, purpose)}"

    @classmethod
    def _function_app_name(cls, name: str) -> str:
        return f"pulumiweb-{cls._unique_suffix(name, 'function-app')[:16]}"
