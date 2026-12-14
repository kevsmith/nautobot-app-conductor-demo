"""Demo jobs for Conductor workflows.

Nautobot loads these jobs when it syncs this repository as a Git repository that provides jobs. Each job sets
`has_sensitive_variables = False`, because Conductor refuses jobs that are flagged as having sensitive variables.
"""

import random
import time

from nautobot.apps.jobs import IntegerVar, Job, StringVar, register_jobs
from nautobot.extras.models import Tag
from nautobot_tools.jobs.ping import PingJob

name = "Conductor Demo"  # pylint: disable=invalid-name


def read_field(result, field):
    """Return a field of a ping result, which is a dict or a `ToolResult`."""
    return result.get(field) if isinstance(result, dict) else getattr(result, field)


class PercentVar(IntegerVar):
    """An integer variable that accepts the values 0 to 100."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, max_value=100, **kwargs)
        self.field_attrs["min_value"] = 0


class Sleep(Job):
    """Wait for a number of seconds, for the cancel demo."""

    seconds = IntegerVar(default=60, min_value=1, description="How long to wait, in seconds.")

    class Meta:
        """Meta attributes."""

        name = "Sleep"
        description = "Wait for a number of seconds."
        has_sensitive_variables = False

    def run(self, seconds):  # pylint: disable=arguments-differ
        """Wait, then return how long it waited."""
        self.logger.info("Sleeping for %s seconds.", seconds)
        time.sleep(seconds)
        return {"slept": seconds}


class StrictPingJob(PingJob):
    """Ping a target, and fail the job when the target does not answer.

    Tools' `PingJob` reports an unanswered ping only in its return value and ends without failing, so a Conductor
    job step that runs it completes either way. This job calls `fail()` for that result, which fails the step.
    """

    class Meta:
        """Meta attributes."""

        name = "Strict Ping (ICMP)"
        description = "Ping a target, and fail the job when the target does not answer."
        has_sensitive_variables = False

    def run(self, *args, **kwargs):
        """Run Tools' ping, then fail the job if the ping did not succeed."""
        result = super().run(*args, **kwargs)
        if read_field(result, "success") is not True and not self._failed:  # pylint: disable=protected-access
            self.fail("The ping to %s did not succeed.\n%s", self.target, read_field(result, "output"))
        return result


class AlwaysSucceed(Job):
    """Succeed every time, for demos of a step that completes."""

    class Meta:
        """Meta attributes."""

        name = "Always Succeed"
        description = "Succeed every time."
        has_sensitive_variables = False

    def run(self):  # pylint: disable=arguments-differ
        """Log and return a success."""
        self.logger.info("Succeeded.")
        return {"succeeded": True}


class AlwaysFail(Job):
    """Fail every time, for demos of a failed step and Retry."""

    class Meta:
        """Meta attributes."""

        name = "Always Fail"
        description = "Fail every time."
        has_sensitive_variables = False

    def run(self):  # pylint: disable=arguments-differ
        """Fail the job."""
        self.fail("This job always fails.")
        return {"succeeded": False}


class SometimesSucceed(Job):
    """Succeed when a random number from 0 to 100 is less than `success_percent`, for demos of Retry."""

    success_percent = PercentVar(default=51, description="The chance that the job succeeds, in percent.")

    class Meta:
        """Meta attributes."""

        name = "Sometimes Succeed"
        description = "Succeed when a random number from 0 to 100 is less than the success percent."
        has_sensitive_variables = False

    def run(self, success_percent):  # pylint: disable=arguments-differ
        """Draw a random number, and fail the job when it is not less than `success_percent`."""
        number = random.random() * 100  # noqa: S311
        succeeded = number < success_percent
        if succeeded:
            self.logger.info("Drew %.1f, which is less than %s.", number, success_percent)
        else:
            self.fail("Drew %.1f, which is not less than %s.", number, success_percent)
        return {"number": number, "succeeded": succeeded}


class ReportCheck(Job):
    """Report in the output whether a Tag exists, and never fail.

    The job never fails, so that the `require` key of the step decides the result of the step.
    """

    tag_name = StringVar(
        default="turn-up-ready",
        description="The name of the Tag. The check reports success when this Tag exists.",
    )

    class Meta:
        """Meta attributes."""

        name = "Report Check"
        description = "Report in the output whether a Tag exists. Never fail."
        has_sensitive_variables = False

    def run(self, tag_name):  # pylint: disable=arguments-differ
        """Log the result and return it under the key `success`."""
        healthy = Tag.objects.filter(name=tag_name).exists()
        self.logger.info("Tag '%s' exists: %s.", tag_name, healthy)
        return {"success": healthy}


register_jobs(Sleep, StrictPingJob, AlwaysSucceed, AlwaysFail, SometimesSucceed, ReportCheck)
