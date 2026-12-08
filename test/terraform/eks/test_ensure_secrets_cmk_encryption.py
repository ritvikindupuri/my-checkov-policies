from pathlib import Path

from checkov.common.models.enums import CheckResult
from checkov.runner_filter import RunnerFilter
from checkov.terraform.runner import Runner
from checkov.terraform.plan_runner import Runner as TFPlanRunner

CHECKS_DIR = Path(__file__).parents[3] / "checks"
RESOURCES_DIR = Path(__file__).parents[2] / "resources" / "terraform" / "eks" / "ensure_secrets_cmk_encryption"


def _scan_by_resource(tf_dir: Path, check_id: str) -> dict[str, CheckResult]:
    runner = Runner()
    report = runner.run(
        root_folder=str(tf_dir),
        external_checks_dir=[str(CHECKS_DIR)],
        runner_filter=RunnerFilter(checks=[check_id]),
    )
    return {r.resource: r.check_result["result"] for r in report.passed_checks + report.failed_checks}


def _scan_plan_by_resource(plan_file: Path, check_id: str) -> dict[str, CheckResult]:
    runner = TFPlanRunner()
    report = runner.run(
        files=[str(plan_file)],
        external_checks_dir=[str(CHECKS_DIR)],
        runner_filter=RunnerFilter(checks=[check_id]),
    )
    return {r.resource: r.check_result["result"] for r in report.passed_checks + report.failed_checks}


class TestEnsureSecretsCmkEncryption:
    """CKV_XM_AWS_EKS_51 — aws_eks_cluster must encrypt secrets with a customer managed KMS key."""

    CHECK_ID = "CKV_XM_AWS_EKS_51"

    def test_cluster_with_cmk_secrets_passes(self):
        results = _scan_by_resource(RESOURCES_DIR / "pass", self.CHECK_ID)
        assert results == {"aws_eks_cluster.pass_cmk": CheckResult.PASSED}

    def test_cluster_non_compliant_cases_fail(self):
        results = _scan_by_resource(RESOURCES_DIR / "fail", self.CHECK_ID)
        assert len(results) == 4
        assert CheckResult.PASSED not in results.values()
        assert results["aws_eks_cluster.fail_missing_config"] == CheckResult.FAILED
        assert results["aws_eks_cluster.fail_empty_key"] == CheckResult.FAILED
        assert results["aws_eks_cluster.fail_resources_not_secrets"] == CheckResult.FAILED
        assert results["aws_eks_cluster.fail_aws_managed_alias"] == CheckResult.FAILED

    def test_cluster_missing_provider_block_fails(self):
        # Covers encryption_config.provider.key_arn exists when encryption_config omits provider{}
        results = _scan_by_resource(RESOURCES_DIR / "fail_missing_provider", self.CHECK_ID)
        assert results == {"aws_eks_cluster.fail_missing_provider_block": CheckResult.FAILED}

    def test_cluster_with_cmk_secrets_passes_plan(self):
        results = _scan_plan_by_resource(RESOURCES_DIR / "pass" / "tfplan.json", self.CHECK_ID)
        assert results == {"aws_eks_cluster.pass_cmk": CheckResult.PASSED}

    def test_cluster_non_compliant_cases_fail_plan(self):
        results = _scan_plan_by_resource(RESOURCES_DIR / "fail" / "tfplan.json", self.CHECK_ID)
        assert len(results) == 4
        assert CheckResult.PASSED not in results.values()
        assert results["aws_eks_cluster.fail_missing_config"] == CheckResult.FAILED
        assert results["aws_eks_cluster.fail_empty_key"] == CheckResult.FAILED
        assert results["aws_eks_cluster.fail_resources_not_secrets"] == CheckResult.FAILED
        assert results["aws_eks_cluster.fail_aws_managed_alias"] == CheckResult.FAILED

    def test_cluster_inside_module_passes(self):
        results = _scan_by_resource(RESOURCES_DIR / "module", self.CHECK_ID)
        assert len(results) == 1
        assert list(results.values()) == [CheckResult.PASSED]
        assert any("aws_eks_cluster.module_cluster" in k for k in results)

    def test_non_eks_resources_ignored(self):
        # Confirms check does not inadvertently evaluate non-EKS resources if resource_types is modified
        results = _scan_by_resource(RESOURCES_DIR / "non_eks", self.CHECK_ID)
        assert results == {}

    def test_unresolved_variable_drops_from_directory_scan(self):
        # Unresolved variable without default must never fail open as PASSED
        results = _scan_by_resource(RESOURCES_DIR / "unresolved_var", self.CHECK_ID)
        assert results == {}
