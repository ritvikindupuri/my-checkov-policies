from pathlib import Path

from checkov.common.models.enums import CheckResult
from checkov.runner_filter import RunnerFilter
from checkov.terraform.runner import Runner
from checkov.terraform.plan_runner import Runner as TFPlanRunner

CHECKS_DIR = Path(__file__).parents[3] / "checks"
RESOURCES_DIR = Path(__file__).parents[2] / "resources" / "terraform" / "ec2" / "ensure_root_volume_cmk_encryption"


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


class TestEnsureRootVolumeCmkEncryption:
    """CKV_XM_AWS_EC2_61 — EC2 instance and spot request root_block_device must use a customer managed KMS key ARN."""

    CHECK_ID = "CKV_XM_AWS_EC2_61"

    def test_instance_with_cmk_root_volume_passes(self):
        results = _scan_by_resource(RESOURCES_DIR / "pass", self.CHECK_ID)
        assert len(results) == 5
        assert results["aws_instance.pass_cmk_root"] == CheckResult.PASSED
        assert results["aws_spot_instance_request.pass_spot_cmk_root"] == CheckResult.PASSED
        assert results["aws_instance.pass_govcloud_cmk_root"] == CheckResult.PASSED
        assert results["aws_instance.pass_cn_cmk_root"] == CheckResult.PASSED
        assert results["aws_instance.pass_customer_alias_arn"] == CheckResult.PASSED

    def test_instance_non_compliant_cases_fail(self):
        results = _scan_by_resource(RESOURCES_DIR / "fail", self.CHECK_ID)
        assert len(results) == 10
        assert CheckResult.PASSED not in results.values()
        assert results["aws_instance.fail_missing_root_block"] == CheckResult.FAILED
        assert results["aws_instance.fail_aws_managed_key"] == CheckResult.FAILED
        assert results["aws_instance.fail_unencrypted"] == CheckResult.FAILED
        assert results["aws_instance.fail_empty_key"] == CheckResult.FAILED
        assert results["aws_instance.fail_aws_managed_alias"] == CheckResult.FAILED
        assert results["aws_instance.fail_bare_key_id"] == CheckResult.FAILED
        assert results["aws_instance.fail_bare_alias"] == CheckResult.FAILED
        assert results["aws_spot_instance_request.fail_spot_unencrypted"] == CheckResult.FAILED
        assert results["aws_instance.fail_unencrypted_with_key"] == CheckResult.FAILED
        assert results["aws_instance.fail_govcloud_aws_managed_alias"] == CheckResult.FAILED

    def test_instance_with_cmk_root_volume_passes_plan(self):
        results = _scan_plan_by_resource(RESOURCES_DIR / "pass" / "tfplan.json", self.CHECK_ID)
        assert len(results) == 5
        assert results["aws_instance.pass_cmk_root"] == CheckResult.PASSED
        assert results["aws_spot_instance_request.pass_spot_cmk_root"] == CheckResult.PASSED
        assert results["aws_instance.pass_govcloud_cmk_root"] == CheckResult.PASSED
        assert results["aws_instance.pass_cn_cmk_root"] == CheckResult.PASSED
        assert results["aws_instance.pass_customer_alias_arn"] == CheckResult.PASSED

    def test_instance_non_compliant_cases_fail_plan(self):
        results = _scan_plan_by_resource(RESOURCES_DIR / "fail" / "tfplan.json", self.CHECK_ID)
        assert len(results) == 10
        assert CheckResult.PASSED not in results.values()
        assert results["aws_instance.fail_missing_root_block"] == CheckResult.FAILED
        assert results["aws_instance.fail_aws_managed_key"] == CheckResult.FAILED
        assert results["aws_instance.fail_unencrypted"] == CheckResult.FAILED
        assert results["aws_instance.fail_empty_key"] == CheckResult.FAILED
        assert results["aws_instance.fail_aws_managed_alias"] == CheckResult.FAILED
        assert results["aws_instance.fail_bare_key_id"] == CheckResult.FAILED
        assert results["aws_instance.fail_bare_alias"] == CheckResult.FAILED
        assert results["aws_spot_instance_request.fail_spot_unencrypted"] == CheckResult.FAILED
        assert results["aws_instance.fail_unencrypted_with_key"] == CheckResult.FAILED
        assert results["aws_instance.fail_govcloud_aws_managed_alias"] == CheckResult.FAILED

    def test_instance_inside_module_passes(self):
        results = _scan_by_resource(RESOURCES_DIR / "module", self.CHECK_ID)
        assert len(results) == 1
        assert list(results.values()) == [CheckResult.PASSED]
        assert any("aws_instance.module_instance" in k for k in results)

    def test_non_ec2_resources_ignored(self):
        results = _scan_by_resource(RESOURCES_DIR / "non_ec2", self.CHECK_ID)
        assert results == {}

    def test_unresolved_variable_drops_from_directory_scan(self):
        results = _scan_by_resource(RESOURCES_DIR / "unresolved_var", self.CHECK_ID)
        assert results == {}
