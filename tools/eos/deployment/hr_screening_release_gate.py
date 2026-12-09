"""
TITLE: WILSY OS HR Protected Applicant Production Release Gate
VERSION: v1.7.0-PRIVATE-AWS-ENDPOINT-REQUIREMENT
AUTHORITY: WILSY OS production release engineering; read-only verification.
EPITOME: Reject deployment when the chosen ECS runtime lacks durable applicant KMS identity, role isolation or a running service.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/deployment/hr_screening_release_gate.py
COLLABORATION / OWNERSHIP: EOS HR protected applicant registry; AWS KMS, IAM, ECS.
CERTIFICATION / UPDATE DATE: 2026-12-09.
CHANGELOG: v1.7.0-PRIVATE-AWS-ENDPOINT-REQUIREMENT requires active private KMS, Secrets Manager, ECR API/DKR, CloudWatch Logs interface endpoints and S3 gateway; no NAT substitution proves isolation.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No applicant record access, tokens, secret values, key plaintext or document bytes; only whitelisted release states.
TENANT BOUNDARY: Runtime task must not enable disposable isolated test crypto.
AUTHORITY BOUNDARY: Read-only AWS preflight; no IAM, ECS, KMS or database mutation.
FINANCIAL AUTHORITY BOUNDARY: No purchasing, budgeting or financial execution.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any

REGION = "af-south-1"
KEY_ENV = "WILSY_HR_APPLICANT_KMS_KEY_ID"
DISPOSABLE = {"WILSY_ENGINEERING_MANAGED_HR", "WILSY_ENGINEERING_TEST_MODE"}
KMS_KEY_ARN = re.compile(r"^arn:aws:kms:af-south-1:[0-9]{12}:key/[0-9a-f-]{36}$")
_ALLOWED_ENV = {KEY_ENV, "AWS_REGION", "WILSY_ENV", "WILSY_HR_APPLICANT_KMS_PROVIDER"}
VERSION = "v1.7.0-PRIVATE-AWS-ENDPOINT-REQUIREMENT"


def audit_task_definition(task: dict[str, Any], *, container: str, key_arn: str) -> list[str]:
    """Deterministic pure check; does not read secret values or applicant records."""
    failures: list[str] = []
    matching = [c for c in task.get("containerDefinitions", []) if c.get("name") == container]
    if len(matching) != 1:
        return ["HR_CONTAINER_NOT_UNIQUE"]
    item = matching[0]
    names = [e.get("name") for e in item.get("environment", [])]
    if len(names) != len(set(names)):
        failures.append("DUPLICATE_ENVIRONMENT_VARIABLE")
    env = {x.get("name"): x.get("value") for x in item.get("environment", []) if x.get("name") in _ALLOWED_ENV}
    if env.get(KEY_ENV) != key_arn or not KMS_KEY_ARN.fullmatch(str(key_arn)):
        failures.append("APPLICANT_KMS_KEY_NOT_PINNED")
    if env.get("AWS_REGION") != REGION:
        failures.append("APPLICANT_KMS_REGION_MISSING")
    # Database connection strings may contain passwords. Never allow them as
    # cleartext task-definition environment values.
    if any(name in names for name in ("MONGODB_URI", "MONGO_URI", "DATABASE_URL")):
        failures.append("PLAINTEXT_DATABASE_URI_IN_TASK_DEFINITION")
    secret_names = [secret.get("name") for secret in item.get("secrets", [])]
    if len(secret_names) != len(set(secret_names)):
        failures.append("DUPLICATE_SECRET_NAME")
    # ECS can inject secrets after plain environment values. A secret with the
    # same name could silently override the audited key, region or env label.
    if set(names).intersection(secret_names):
        failures.append("ENVIRONMENT_SECRET_NAME_COLLISION")
    if any(key in secret_names for key in (KEY_ENV, "WILSY_ENV", "AWS_REGION")):
        failures.append("RELEASE_IDENTITY_SECRET_OVERRIDE")
    if "MONGODB_URI" not in secret_names:
        failures.append("DATABASE_URI_SECRET_NOT_MOUNTED")
    for secret in item.get("secrets", []):
        if secret.get("name") == "MONGODB_URI":
            secret_ref = secret.get("valueFrom", "")
            if not isinstance(secret_ref, str) or not (
                secret_ref.startswith("arn:aws:secretsmanager:af-south-1:")
                or secret_ref.startswith("arn:aws:ssm:af-south-1:")
            ):
                failures.append("DATABASE_URI_SECRET_SOURCE_INVALID")
    if any(name in secret_names for name in DISPOSABLE):
        failures.append("ENGINEERING_ISOLATION_SECRET_PRESENT")
    if env.get("WILSY_HR_APPLICANT_KMS_PROVIDER"):
        failures.append("DISPOSABLE_CRYPTO_PROVIDER_PRESENT")
    if any(name in names for name in DISPOSABLE):
        failures.append("ENGINEERING_ISOLATION_FLAG_PRESENT")
    if env.get("WILSY_ENV") != "production":
        failures.append("PRODUCTION_ENVIRONMENT_IDENTITY_REQUIRED")
    # Mutable image tags can silently replace a certified running revision.
    # Production requires an image manifest digest pinned in the ECS task.
    image = item.get("image", "")
    if not isinstance(image, str) or not re.search(r"@sha256:[0-9a-f]{64}$", image):
        failures.append("HR_CONTAINER_IMAGE_DIGEST_NOT_PINNED")
    owner_account = key_arn.split(":")[4]
    if not re.fullmatch(
        rf"{owner_account}\.dkr\.ecr\.af-south-1\.amazonaws\.com/"
        r"[A-Za-z0-9_./-]+@sha256:[0-9a-f]{64}", str(image),
    ):
        failures.append("HR_IMAGE_ACCOUNT_OR_REGION_MISMATCH")
    # IAM roles must belong to the exact AWS account that owns the KMS key.
    for role_field in ("taskRoleArn", "executionRoleArn"):
        role = task.get(role_field, "")
        if role and not role.startswith(f"arn:aws:iam::{owner_account}:role/"):
            failures.append("HR_RUNTIME_ROLE_ACCOUNT_MISMATCH")
    if not task.get("taskRoleArn"):
        failures.append("HR_TASK_ROLE_MISSING")
    if not task.get("executionRoleArn"):
        failures.append("HR_EXECUTION_ROLE_MISSING")
    return failures


def audit_network_isolation(
    service: dict[str, Any], *, subnets: list[dict[str, Any]],
    vpcs: list[dict[str, Any]],
) -> list[str]:
    """Demand a non-default VPC, private subnet configuration and no public IP.

    A non-default VPC alone cannot prove network security; the release still
    requires independently verified security groups, endpoints and routing.
    """
    failures: list[str] = []
    config = service.get("networkConfiguration", {}).get("awsvpcConfiguration", {})
    if config.get("assignPublicIp") != "DISABLED":
        failures.append("HR_PUBLIC_TASK_ADDRESS_NOT_DISABLED")
    chosen = config.get("subnets", [])
    if not chosen or len(set(chosen)) != len(chosen):
        failures.append("HR_PRIVATE_SUBNET_SELECTION_INVALID")
    inventory = {subnet.get("SubnetId"): subnet for subnet in subnets}
    for subnet_id in chosen:
        subnet = inventory.get(subnet_id)
        if subnet is None or subnet.get("MapPublicIpOnLaunch") or subnet.get("DefaultForAz"):
            failures.append("HR_PRIVATE_SUBNET_NOT_VERIFIED")
            break
    chosen_vpcs = {subnet.get("VpcId") for subnet in subnets if subnet.get("SubnetId") in chosen}
    if len(chosen_vpcs) != 1:
        failures.append("HR_SINGLE_ISOLATED_VPC_REQUIRED")
    else:
        matches = [record for record in vpcs if record.get("VpcId") in chosen_vpcs]
        if len(matches) != 1 or matches[0].get("IsDefault") is not False:
            failures.append("HR_NONDEFAULT_VPC_NOT_VERIFIED")
    if not config.get("securityGroups"):
        failures.append("HR_SECURITY_GROUP_REQUIRED")
    return sorted(set(failures))


def audit_security_groups(
    selected: list[str], groups: list[dict[str, Any]],
) -> list[str]:
    """Reject Internet-origin database/API ingress; no open-world shortcuts."""
    failures: list[str] = []
    inventory = {group.get("GroupId"): group for group in groups}
    if not selected:
        return ["HR_SECURITY_GROUP_REQUIRED"]
    if any(group_id not in inventory for group_id in selected):
        failures.append("HR_SECURITY_GROUP_NOT_RESOLVED")
    for group_id in selected:
        group = inventory.get(group_id)
        if not group:
            continue
        for permission in group.get("IpPermissions", []):
            if any(block.get("CidrIp") == "0.0.0.0/0"
                   for block in permission.get("IpRanges", [])):
                failures.append("HR_PUBLIC_IPV4_INGRESS_PRESENT")
            if any(block.get("CidrIpv6") == "::/0"
                   for block in permission.get("Ipv6Ranges", [])):
                failures.append("HR_PUBLIC_IPV6_INGRESS_PRESENT")
        for permission in group.get("IpPermissionsEgress", []):
            if permission.get("IpProtocol") == "-1":
                failures.append("HR_UNRESTRICTED_EGRESS_PRESENT")
            if permission.get("IpRanges") or permission.get("Ipv6Ranges"):
                failures.append("HR_IP_CIDR_EGRESS_PRESENT")
            if not permission.get("UserIdGroupPairs"):
                failures.append("HR_EGRESS_PEER_GROUP_NOT_VERIFIED")
    return sorted(set(failures))


def audit_private_routes(
    selected_subnets: list[str], route_tables: list[dict[str, Any]],
) -> list[str]:
    """Fail when any service subnet uses an unspecified or public IGW route.

    A private route table may use NAT for controlled outbound traffic; endpoint,
    security-group and data-store admission still require separate validation.
    """
    failures: list[str] = []
    for subnet_id in selected_subnets:
        matched = [
            route_table for route_table in route_tables
            if any(assoc.get("SubnetId") == subnet_id
                   for assoc in route_table.get("Associations", []))
        ]
        if len(matched) != 1:
            failures.append("HR_PRIVATE_SUBNET_ROUTE_NOT_EXPLICIT")
            continue
        if any(
            route.get("GatewayId", "").startswith("igw-")
            or route.get("EgressOnlyInternetGatewayId")
            for route in matched[0].get("Routes", [])
        ):
            failures.append("HR_PUBLIC_INTERNET_GATEWAY_ROUTE_PRESENT")
    return sorted(set(failures))


REQUIRED_VPC_ENDPOINTS = frozenset({
    "kms", "secretsmanager", "ecr.api", "ecr.dkr", "logs", "s3",
})


def audit_vpc_endpoints(
    *, vpc_id: str, endpoints: list[dict[str, Any]],
) -> list[str]:
    """Verify available private AWS control/data plane endpoints for EOS.

    Provider networking and application readback are separate gates.
    """
    failures: list[str] = []
    for name in sorted(REQUIRED_VPC_ENDPOINTS):
        service = f"com.amazonaws.{REGION}.{name}"
        matching = [
            e for e in endpoints if e.get("VpcId") == vpc_id
            and e.get("ServiceName") == service
            and e.get("State") == "available"
        ]
        if len(matching) != 1:
            failures.append("HR_PRIVATE_VPC_ENDPOINT_MISSING_" + name.replace(".", "_").upper())
            continue
        endpoint = matching[0]
        if name == "s3":
            if endpoint.get("VpcEndpointType") != "Gateway" or not endpoint.get("RouteTableIds"):
                failures.append("HR_S3_PRIVATE_GATEWAY_NOT_VERIFIED")
        else:
            if (endpoint.get("VpcEndpointType") != "Interface"
                or endpoint.get("PrivateDnsEnabled") is not True
                or len(endpoint.get("SubnetIds") or []) < 2
                or not endpoint.get("Groups")):
                failures.append("HR_PRIVATE_INTERFACE_ENDPOINT_NOT_VERIFIED")
    return sorted(set(failures))


def evaluate_service(description: dict[str, Any], running_tasks: list[dict[str, Any]]) -> list[str]:
    reasons = []
    if description.get("status") != "ACTIVE":
        reasons.append("HR_SERVICE_NOT_ACTIVE")
    if description.get("desiredCount", 0) < 1:
        reasons.append("HR_SERVICE_DESIRED_COUNT_ZERO")
    if description.get("runningCount", 0) < 1:
        reasons.append("HR_SERVICE_HAS_NO_RUNNING_TASK")
    expected_definition = description.get("taskDefinition")
    desired = description.get("desiredCount", 0)
    if (not expected_definition or not isinstance(desired, int) or desired < 1
        or len(running_tasks) < desired or not all(
            t.get("lastStatus") == "RUNNING"
            and t.get("healthStatus") == "HEALTHY"
            and t.get("taskDefinitionArn") == expected_definition
            for t in running_tasks
        )):
        reasons.append("HR_RUNTIME_HEALTH_OR_REVISION_NOT_VERIFIED")
    return reasons


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only HR candidate-identity production release gate")
    parser.add_argument("--cluster", required=True)
    parser.add_argument("--service", required=True)
    parser.add_argument("--container", default="python-eos")
    parser.add_argument("--kms-key-arn", required=True)
    parser.add_argument("--region", default=REGION)
    args = parser.parse_args()
    if args.region != REGION or not KMS_KEY_ARN.fullmatch(args.kms_key_arn):
        print("HR_PRODUCTION_GATE_DENIED: INVALID_REGION_OR_KEY_IDENTIFIER")
        return 2
    import boto3

    ecs = boto3.client("ecs", region_name=args.region)
    kms = boto3.client("kms", region_name=args.region)
    iam = boto3.client("iam")
    failures: list[str] = []
    services = ecs.describe_services(cluster=args.cluster, services=[args.service]).get("services", [])
    if len(services) != 1:
        print("HR_PRODUCTION_GATE_DENIED: HR_SERVICE_NOT_FOUND")
        return 1
    service = services[0]
    arn = service.get("taskDefinition")
    if not arn:
        print("HR_PRODUCTION_GATE_DENIED: TASK_DEFINITION_UNAVAILABLE")
        return 1
    task = ecs.describe_task_definition(taskDefinition=arn)["taskDefinition"]
    failures.extend(audit_task_definition(task, container=args.container, key_arn=args.kms_key_arn))
    task_arns = ecs.list_tasks(cluster=args.cluster, serviceName=args.service, desiredStatus="RUNNING").get("taskArns", [])
    running = ecs.describe_tasks(cluster=args.cluster, tasks=task_arns).get("tasks", []) if task_arns else []
    failures.extend(evaluate_service(service, running))
    network_config = service.get("networkConfiguration", {}).get("awsvpcConfiguration", {})
    subnet_ids = network_config.get("subnets") or []
    subnet_inventory = []
    if subnet_ids:
        ec2 = boto3.client("ec2", region_name=args.region)
        subnet_inventory = ec2.describe_subnets(SubnetIds=subnet_ids).get("Subnets", [])
    chosen_vpc_ids = sorted({row["VpcId"] for row in subnet_inventory if row.get("VpcId")})
    vpc_inventory = (
        ec2.describe_vpcs(VpcIds=chosen_vpc_ids).get("Vpcs", [])
        if subnet_ids and chosen_vpc_ids else []
    )
    failures.extend(audit_network_isolation(
        service, subnets=subnet_inventory, vpcs=vpc_inventory,
    ))
    route_tables = (
        ec2.describe_route_tables(Filters=[
            {"Name":"association.subnet-id", "Values":subnet_ids},
        ]).get("RouteTables", [])
        if subnet_ids else []
    )
    failures.extend(audit_private_routes(subnet_ids, route_tables))
    if len(chosen_vpc_ids) == 1:
        endpoint_inventory = ec2.describe_vpc_endpoints(Filters=[
            {"Name":"vpc-id", "Values":chosen_vpc_ids},
        ]).get("VpcEndpoints", [])
        failures.extend(audit_vpc_endpoints(
            vpc_id=chosen_vpc_ids[0], endpoints=endpoint_inventory,
        ))
    else:
        failures.append("HR_PRIVATE_VPC_ENDPOINT_INVENTORY_UNAVAILABLE")
    selected_security_groups = network_config.get("securityGroups") or []
    security_group_inventory = (
        ec2.describe_security_groups(GroupIds=selected_security_groups).get("SecurityGroups", [])
        if subnet_ids and selected_security_groups else []
    )
    failures.extend(audit_security_groups(
        selected_security_groups, security_group_inventory,
    ))
    metadata = kms.describe_key(KeyId=args.kms_key_arn)["KeyMetadata"]
    if metadata.get("KeyState") != "Enabled" or metadata.get("KeyUsage") != "ENCRYPT_DECRYPT" or metadata.get("KeyManager") != "CUSTOMER":
        failures.append("HR_APPLICANT_KMS_KEY_UNUSABLE")
    # Principal simulation checks possession, but key policies/grants and runtime
    # network conditions must still be accepted by actual protected reads.
    role_arn = task.get("taskRoleArn", "")
    if role_arn:
        permission = iam.simulate_principal_policy(
            PolicySourceArn=role_arn,
            ActionNames=["kms:Encrypt", "kms:Decrypt"],
            ResourceArns=[args.kms_key_arn],
            ContextEntries=[{
                "ContextKeyName": "kms:EncryptionContext:schema",
                "ContextKeyValues": ["wilsy.hr.applicant_profile.v1"],
                "ContextKeyType": "string",
            }],
        )
        for item in permission.get("EvaluationResults", []):
            if item.get("EvalDecision") != "allowed":
                failures.append("HR_TASK_ROLE_KMS_PERMISSION_DENIED")
                break
    result = "HR_PRODUCTION_GATE_PASS" if not failures else "HR_PRODUCTION_GATE_DENIED"
    print(json.dumps({"status":result, "reasons":sorted(set(failures)),
                      "taskDefinition":arn, "keyState":metadata.get("KeyState"),
                      "runningTaskCount":len(running)}, sort_keys=True))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())

# ARTIFACT: tools/eos/deployment/hr_screening_release_gate.py
# VERSION: v1.7.0-PRIVATE-AWS-ENDPOINT-REQUIREMENT
# AUTHORITY BOUNDARY: Read-only release checks; no service or IAM mutation.
# TENANT POSTURE: Rejects temporary test providers and region/key substitutions.
# FAIL-CLOSED POSTURE: All missing task, service, IAM or key conditions deny promotion.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
