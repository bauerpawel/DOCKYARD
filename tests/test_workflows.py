import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"
BASH = shutil.which("bash")
if BASH and "system32" in BASH.lower():  # the WSL launcher, which does not see Windows paths
    BASH = None


def _upload_steps():
    for workflow in sorted(WORKFLOWS.glob("*.yml")):
        jobs = yaml.safe_load(workflow.read_text(encoding="utf-8")).get("jobs") or {}
        for job_name, job in jobs.items():
            for step in job.get("steps") or []:
                if str(step.get("uses", "")).startswith("actions/upload-artifact@"):
                    yield pytest.param(step, id=f"{workflow.name}:{job_name}")


@pytest.mark.parametrize("step", list(_upload_steps()))
def test_site_artifacts_keep_hidden_files(step):
    # upload-artifact skips dot paths by default. Without docs/.well-known the publish job
    # deletes the MCP server card from main, and deploy/refresh.php refuses that release.
    paths = str(step["with"]["path"]).split()
    if "docs" not in paths:
        pytest.skip("this artifact does not carry the site")
    assert step["with"].get("include-hidden-files") is True


def _git(*args, cwd):
    identity = ["-c", "user.name=test", "-c", "user.email=test@example.com"]
    done = subprocess.run(["git", *identity, *args], cwd=cwd, check=True, capture_output=True, text=True)
    return done.stdout.strip()


def _run_publish_push(tmp_path, rejections):
    """Run the step that moves main against a remote that refuses the first pushes.

    Returns the exit code, the commit the job publishes, main on the remote before and after, and the push count.
    """
    remote, clone = tmp_path / "remote.git", tmp_path / "clone"
    _git("init", "-q", "--bare", "-b", "main", str(remote), cwd=tmp_path)
    _git("clone", "-q", str(remote), str(clone), cwd=tmp_path)
    _git("commit", "-q", "--allow-empty", "-m", "base", cwd=clone)
    _git("push", "-q", "origin", "HEAD:refs/heads/main", cwd=clone)
    _git("commit", "-q", "--allow-empty", "-m", "generated", cwd=clone)
    before = _git("rev-parse", "main", cwd=remote)
    hook = remote / "hooks" / "pre-receive"
    hook.write_text(
        f'#!/bin/sh\necho push >> pushes\n[ "$(wc -l < pushes)" -gt {rejections} ]\n',
        encoding="utf-8", newline="\n",
    )
    hook.chmod(0o755)

    job = yaml.safe_load((WORKFLOWS / "publish-generated.yml").read_text(encoding="utf-8"))["jobs"]["publish"]
    step = next(s for s in job["steps"] if s.get("name") == "Move the branch to the tested commit")
    script = tmp_path / "step.sh"
    script.write_text("sleep() { :; }\n" + step["run"], encoding="utf-8", newline="\n")
    done = subprocess.run(
        [BASH, "-e", str(script)], cwd=clone, env={**os.environ, "GITHUB_REF": "refs/heads/main"},
        capture_output=True, text=True, timeout=60,
    )
    pushes = len((remote / "pushes").read_text(encoding="utf-8").split())
    return done.returncode, _git("rev-parse", "HEAD", cwd=clone), before, _git("rev-parse", "main", cwd=remote), pushes


@pytest.mark.skipif(BASH is None, reason="bash is not available")
def test_publish_retries_a_push_that_branch_protection_rejects_at_first(tmp_path):
    # 2026-12-02: GitHub refused the push with GH006 two seconds after the required statuses were recorded.
    code, commit, _, main, pushes = _run_publish_push(tmp_path, rejections=2)
    assert (code, main, pushes) == (0, commit, 3)


@pytest.mark.skipif(BASH is None, reason="bash is not available")
def test_publish_fails_when_branch_protection_keeps_rejecting_the_push(tmp_path):
    code, _, before, main, pushes = _run_publish_push(tmp_path, rejections=1000)
    assert code != 0
    assert main == before
    assert pushes > 1
