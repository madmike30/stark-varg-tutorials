"""Run offline checks against the committed tree on the approved isolated SSH runner."""
import re
import subprocess
import sys

PREFIX = ["ssh", "agentfactory-ci", "sudo", "-n", "-Hu", "starkvideosci", "/etc/stark-videos-ci/exec"]


def main():
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Expected a Git commit")
    target = f"check-{revision}"
    print("Checking", revision, flush=True)
    with subprocess.Popen(["git", "archive", "--prefix=" + target + "/", revision], stdout=subprocess.PIPE) as archive:
        subprocess.run(PREFIX + ["tar", "xf", "-"], stdin=archive.stdout, check=True)
        if archive.wait():
            raise RuntimeError("Git archive failed")
    subprocess.run(PREFIX + ["env", "-C", target, "python", "-B", "-m", "unittest", "discover", "-s", "tests"], check=True)
    return subprocess.call(PREFIX + ["env", "-C", target, "python", "-B", "scripts/check_integrity.py"])


if __name__ == "__main__":
    sys.exit(main())
