"""Demo jobs for Conductor workflows.

Nautobot loads these jobs when it syncs this repository as a Git repository that provides jobs. Each job sets
`has_sensitive_variables = False`, because Conductor refuses jobs that are flagged as having sensitive variables.
"""

import random
import time

from nautobot.apps.jobs import IntegerVar, Job, JSONVar, ObjectVar, StringVar, register_jobs
from nautobot.dcim.models import Device
from nautobot.extras.models import Status
from nautobot_tools.jobs.ping import PingJob

name = "Conductor Demo"  # pylint: disable=invalid-name


class SetDeviceStatus(Job):
    """Set the status of a device."""

    device = ObjectVar(model=Device)
    status = StringVar(description="The name of the status to set, for example Active.")

    class Meta:
        """Meta attributes."""

        name = "Set Device Status"
        description = "Set the status of a device."
        has_sensitive_variables = False

    def run(self, device, status):  # pylint: disable=arguments-differ
        """Set the device's status and return the device and the status."""
        device.status = Status.objects.get_for_model(Device).get(name=status)
        device.validated_save()
        self.logger.info("Set the status of %s to %s.", device, status, extra={"object": device})
        return {"device": str(device.pk), "status": status}


class CloseChange(Job):
    """Close a change request. The demo only logs it."""

    change_id = StringVar(description="The change request ID.")
    precheck = JSONVar(required=False, description="The result of the precheck, for the change record.")

    class Meta:
        """Meta attributes."""

        name = "Close Change"
        description = "Close a change request. The demo only logs it."
        has_sensitive_variables = False

    def run(self, change_id, precheck):  # pylint: disable=arguments-differ
        """Log the change request as closed and return it."""
        self.logger.info("Closed change %s.", change_id)
        return {"change_id": change_id, "closed": True, "precheck": precheck}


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
        # The ping's success path returns a dict. Its exception path returns a ToolResult and has already failed the job.
        success = result.get("success") if isinstance(result, dict) else result.success
        if success is not True and not self._failed:  # pylint: disable=protected-access
            output = result.get("output") if isinstance(result, dict) else result.output
            self.fail("The ping to %s did not succeed.\n%s", self.target, output)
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
    """Succeed when a random number from 0.0 to 1.0 is less than 0.51, for demos of Retry."""

    threshold = 0.51

    class Meta:
        """Meta attributes."""

        name = "Sometimes Succeed"
        description = "Succeed when a random number from 0.0 to 1.0 is less than 0.51."
        has_sensitive_variables = False

    def run(self):  # pylint: disable=arguments-differ
        """Draw a random number, and fail the job when it is not less than the threshold."""
        number = random.random()  # noqa: S311 - a demo outcome, not a secret
        succeeded = number < self.threshold
        if succeeded:
            self.logger.info("Drew %.3f, which is less than %s.", number, self.threshold)
        else:
            self.fail("Drew %.3f, which is not less than %s.", number, self.threshold)
        return {"number": number, "succeeded": succeeded}


register_jobs(SetDeviceStatus, CloseChange, Sleep, StrictPingJob, AlwaysSucceed, AlwaysFail, SometimesSucceed)
