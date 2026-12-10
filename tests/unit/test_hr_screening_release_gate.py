"""TITLE: WILSY HR Production Release Gate Regression Suite.
VERSION: v1.7.0-REQUIRE-PRIVATE-AWS-ENDPOINTS
AUTHORITY: CI-only gate regression certification.
EPITOME: Reject missing KMS, disposable crypto, missing roles, and absent runtime.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_screening_release_gate.py
COLLABORATION / OWNERSHIP: EOS deployment HR screening gate.
CERTIFICATION / UPDATE DATE: 2026-12-09.
CHANGELOG: v1.7.0-REQUIRE-PRIVATE-AWS-ENDPOINTS certifies task identity custody, isolated test provider denial, and no-task deployment boundaries.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic configurations only; no credentials or live KMS usage.
TENANT BOUNDARY: Crypto scope is a pinned exact-region, exact-key production identity.
AUTHORITY BOUNDARY: Pure unit tests, no IAM alteration.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

from tools.eos.deployment.hr_screening_release_gate import (
    audit_task_definition, evaluate_service, audit_network_isolation,
    audit_private_routes, audit_security_groups, audit_vpc_endpoints,
)

KEY = "arn:aws:kms:af-south-1:123456789012:key/01234567-89ab-cdef-0123-456789abcdef"


def task(config=None, names=None):
    environment = {
        "WILSY_HR_APPLICANT_KMS_KEY_ID": KEY,
        "AWS_REGION": "af-south-1",
        "WILSY_ENV": "production",
    }
    environment.update(config or {})
    return {
        "taskRoleArn": "arn:aws:iam::123456789012:role/hr-task",
        "executionRoleArn": "arn:aws:iam::123456789012:role/hr-exec",
        "containerDefinitions": [
            {"name": "python-eos",
             "image": "123456789012.dkr.ecr.af-south-1.amazonaws.com/wilsy-eos@sha256:" + "a" * 64,
             "environment": [{"name":name, "value":value} for name,value in environment.items()],
             "secrets":[{"name":"MONGODB_URI","valueFrom":"arn:aws:secretsmanager:af-south-1:123456789012:secret:wilsy/eos/mongodb-TEST"}]},
        ],
    }


def test_release_accepts_scoped_kms_task():
    assert audit_task_definition(task(), container="python-eos", key_arn=KEY) == []


def test_release_blocks_old_evidence_only_task():
    missing = task()
    missing["containerDefinitions"][0]["environment"] = [
        x for x in missing["containerDefinitions"][0]["environment"]
        if x["name"] != "WILSY_HR_APPLICANT_KMS_KEY_ID"
    ]
    assert "APPLICANT_KMS_KEY_NOT_PINNED" in audit_task_definition(
        missing, container="python-eos", key_arn=KEY,
    )


def test_release_denies_inmemory_engineering_crypto():
    configured = task({
        "WILSY_HR_APPLICANT_KMS_PROVIDER": "ISOLATED_AESGCM",
        "WILSY_ENGINEERING_MANAGED_HR": "1",
    })
    errors = audit_task_definition(configured, container="python-eos", key_arn=KEY)
    assert "DISPOSABLE_CRYPTO_PROVIDER_PRESENT" in errors
    assert "ENGINEERING_ISOLATION_FLAG_PRESENT" in errors


def test_release_denies_mutable_image_and_missing_production_environment():
    mutable = task({"WILSY_ENV": ""})
    mutable["containerDefinitions"][0]["image"] = "example:latest"
    issues = audit_task_definition(mutable, container="python-eos", key_arn=KEY)
    assert "HR_CONTAINER_IMAGE_DIGEST_NOT_PINNED" in issues
    assert "PRODUCTION_ENVIRONMENT_IDENTITY_REQUIRED" in issues


def test_release_denies_foreign_account_image_even_if_digest_pinned():
    configured = task()
    configured["containerDefinitions"][0]["image"] = (
        "999999999999.dkr.ecr.af-south-1.amazonaws.com/wilsy-eos@sha256:" + "a" * 64
    )
    assert "HR_IMAGE_ACCOUNT_OR_REGION_MISMATCH" in audit_task_definition(
        configured, container="python-eos", key_arn=KEY,
    )


def test_release_denies_healthy_mixed_revision_rollout():
    service = {
        "status":"ACTIVE", "desiredCount":1, "runningCount":2,
        "taskDefinition":"task-revision:9",
    }
    issues = evaluate_service(service, [
        {"lastStatus":"RUNNING","healthStatus":"HEALTHY",
         "taskDefinitionArn":"task-revision:9"},
        {"lastStatus":"RUNNING","healthStatus":"HEALTHY",
         "taskDefinitionArn":"task-revision:8"},
    ])
    assert "HR_RUNTIME_HEALTH_OR_REVISION_NOT_VERIFIED" in issues


def test_release_denies_foreign_account_iam_role():
    configured = task()
    configured["taskRoleArn"] = "arn:aws:iam::999999999999:role/foreign"
    assert "HR_RUNTIME_ROLE_ACCOUNT_MISMATCH" in audit_task_definition(
        configured, container="python-eos", key_arn=KEY,
    )


def test_release_denies_missing_iam_role():
    configured = task()
    configured["taskRoleArn"] = ""
    assert "HR_TASK_ROLE_MISSING" in audit_task_definition(
        configured, container="python-eos", key_arn=KEY,
    )


def test_release_denies_stopped_service_or_unhealthy_tasks():
    service = {"status":"ACTIVE", "desiredCount":1, "runningCount":0, "taskDefinition":"task-revision:9"}
    errors = evaluate_service(service, [])
    assert "HR_SERVICE_HAS_NO_RUNNING_TASK" in errors
    assert "HR_RUNTIME_HEALTH_OR_REVISION_NOT_VERIFIED" in errors


def test_release_accepts_healthy_running_task():
    service = {"status":"ACTIVE", "desiredCount":1, "runningCount":1, "taskDefinition":"task-revision:9"}
    assert evaluate_service(service, [{
        "lastStatus":"RUNNING", "healthStatus":"HEALTHY", "taskDefinitionArn":"task-revision:9",
    }]) == []




def test_release_denies_stale_healthy_task_revision():
    service = {"status":"ACTIVE", "desiredCount":1, "runningCount":1, "taskDefinition":"task-revision:9"}
    errors = evaluate_service(service, [{
        "lastStatus":"RUNNING", "healthStatus":"HEALTHY", "taskDefinitionArn":"task-revision:8",
    }])
    assert "HR_RUNTIME_HEALTH_OR_REVISION_NOT_VERIFIED" in errors

def test_network_gate_denies_default_vpc_and_public_ip():
    service = {
        "networkConfiguration": {"awsvpcConfiguration": {
            "assignPublicIp": "ENABLED",
            "subnets": ["subnet-example-1"],
            "securityGroups": ["sg-example-1"],
        }},
    }
    subnets = [{
        "SubnetId": "subnet-example-1", "VpcId": "vpc-default",
        "DefaultForAz": True, "MapPublicIpOnLaunch": True,
    }]
    issues = audit_network_isolation(
        service, subnets=subnets,
        vpcs=[{"VpcId":"vpc-default", "IsDefault":True}],
    )
    assert "HR_PUBLIC_TASK_ADDRESS_NOT_DISABLED" in issues
    assert "HR_PRIVATE_SUBNET_NOT_VERIFIED" in issues
    assert "HR_NONDEFAULT_VPC_NOT_VERIFIED" in issues


def test_network_gate_allows_private_nondefault_vpc_configuration():
    service = {
        "networkConfiguration": {"awsvpcConfiguration": {
            "assignPublicIp": "DISABLED",
            "subnets": ["subnet-private-1", "subnet-private-2"],
            "securityGroups": ["sg-application"],
        }},
    }
    subnets = [
        {"SubnetId":"subnet-private-1","VpcId":"vpc-isolated",
         "DefaultForAz":False,"MapPublicIpOnLaunch":False},
        {"SubnetId":"subnet-private-2","VpcId":"vpc-isolated",
         "DefaultForAz":False,"MapPublicIpOnLaunch":False},
    ]
    assert audit_network_isolation(
        service, subnets=subnets,
        vpcs=[{"VpcId":"vpc-isolated", "IsDefault":False}],
    ) == []


def test_network_gate_denies_unknown_parent_vpc():
    service = {
        "networkConfiguration": {"awsvpcConfiguration": {
            "assignPublicIp": "DISABLED", "subnets":["subnet-private-1"],
            "securityGroups":["sg-application"],
        }},
    }
    assert "HR_NONDEFAULT_VPC_NOT_VERIFIED" in audit_network_isolation(
        service,
        subnets=[{"SubnetId":"subnet-private-1","VpcId":"vpc-unknown",
                  "DefaultForAz":False,"MapPublicIpOnLaunch":False}],
        vpcs=[],
    )


def test_route_gate_rejects_internet_gateway_and_implicit_main_table():
    routes = [{
        "Associations":[{"SubnetId":"subnet-a"}],
        "Routes":[{"DestinationCidrBlock":"0.0.0.0/0",
                   "GatewayId":"igw-public"}],
    }]
    reasons = audit_private_routes(["subnet-a","subnet-b"], routes)
    assert "HR_PUBLIC_INTERNET_GATEWAY_ROUTE_PRESENT" in reasons
    assert "HR_PRIVATE_SUBNET_ROUTE_NOT_EXPLICIT" in reasons


def test_route_gate_allows_controlled_nat_egress():
    routes = [{
        "Associations":[{"SubnetId":"subnet-a"}],
        "Routes":[{"DestinationCidrBlock":"0.0.0.0/0",
                   "NatGatewayId":"nat-controlled"}],
    }]
    assert audit_private_routes(["subnet-a"],routes) == []


def test_release_requires_managed_database_uri_not_cleartext():
    invalid = task({"MONGODB_URI":"mongodb://user:password@database"})
    invalid["containerDefinitions"][0]["secrets"] = []
    errors = audit_task_definition(invalid, container="python-eos", key_arn=KEY)
    assert "PLAINTEXT_DATABASE_URI_IN_TASK_DEFINITION" in errors
    assert "DATABASE_URI_SECRET_NOT_MOUNTED" in errors


def test_release_denies_public_security_group_ingress():
    groups = [{
        "GroupId":"sg-app",
        "IpPermissions":[
            {"FromPort":9095,"ToPort":9095,"IpRanges":[{"CidrIp":"0.0.0.0/0"}],
             "Ipv6Ranges":[{"CidrIpv6":"::/0"}]},
        ],
    }]
    errors = audit_security_groups(["sg-app"],groups)
    assert "HR_PUBLIC_IPV4_INGRESS_PRESENT" in errors
    assert "HR_PUBLIC_IPV6_INGRESS_PRESENT" in errors


def test_release_rejects_public_and_unrestricted_egress():
    groups = [{
        "GroupId":"sg-app",
        "IpPermissions":[],
        "IpPermissionsEgress":[{"IpProtocol":"-1",
            "IpRanges":[{"CidrIp":"0.0.0.0/0"}]}],
    }]
    errors = audit_security_groups(["sg-app"],groups)
    assert "HR_UNRESTRICTED_EGRESS_PRESENT" in errors
    assert "HR_IP_CIDR_EGRESS_PRESENT" in errors
    assert "HR_EGRESS_PEER_GROUP_NOT_VERIFIED" in errors


def test_release_accepts_security_group_without_public_ingress():
    groups = [{
        "GroupId":"sg-app",
        "IpPermissions":[
            {"FromPort":9095,"ToPort":9095,"IpRanges":[],
             "Ipv6Ranges":[],"UserIdGroupPairs":[{"GroupId":"sg-internal-ingress"}]},
        ],
        "IpPermissionsEgress":[{"IpProtocol":"tcp","FromPort":443,
            "ToPort":443,"IpRanges":[],"Ipv6Ranges":[],
            "UserIdGroupPairs":[{"GroupId":"sg-vpc-endpoint"}]}],
    }]
    assert audit_security_groups(["sg-app"],groups) == []


def test_release_rejects_secret_override_of_approved_kms_key():
    configured = task()
    configured["containerDefinitions"][0]["secrets"].append({
        "name":"WILSY_HR_APPLICANT_KMS_KEY_ID",
        "valueFrom":"arn:aws:secretsmanager:af-south-1:123456789012:secret:untrusted",
    })
    errors = audit_task_definition(configured, container="python-eos", key_arn=KEY)
    assert "ENVIRONMENT_SECRET_NAME_COLLISION" in errors
    assert "RELEASE_IDENTITY_SECRET_OVERRIDE" in errors


def test_release_denies_missing_private_control_plane_endpoints():
    problems = audit_vpc_endpoints(vpc_id="vpc-private", endpoints=[])
    assert "HR_PRIVATE_VPC_ENDPOINT_MISSING_KMS" in problems
    assert "HR_PRIVATE_VPC_ENDPOINT_MISSING_ECR_API" in problems
    assert "HR_PRIVATE_VPC_ENDPOINT_MISSING_S3" in problems


def test_release_accepts_available_private_endpoint_topology():
    names = ("kms", "secretsmanager", "ecr.api", "ecr.dkr", "logs", "s3")
    endpoints = []
    for name in names:
        values = {
            "VpcId":"vpc-private",
            "ServiceName":"com.amazonaws.af-south-1." + name,
            "State":"available",
        }
        if name == "s3":
            values.update({"VpcEndpointType":"Gateway",
                           "RouteTableIds":["rtb-a","rtb-b"]})
        else:
            values.update({"VpcEndpointType":"Interface",
                           "PrivateDnsEnabled":True,
                           "SubnetIds":["subnet-a","subnet-b"],
                           "Groups":[{"GroupId":"sg-endpoints"}]})
        endpoints.append(values)
    assert audit_vpc_endpoints(vpc_id="vpc-private", endpoints=endpoints) == []


# ARTIFACT: tests/unit/test_hr_screening_release_gate.py
# VERSION: v1.7.0-REQUIRE-PRIVATE-AWS-ENDPOINTS
# AUTHORITY BOUNDARY: Tests only.
# TENANT POSTURE: Synthetic crypto and IAM inputs only.
# FAIL-CLOSED POSTURE: A missing key or runtime rejects promotion.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
