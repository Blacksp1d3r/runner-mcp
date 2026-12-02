import json
import os
from pathlib import Path

import pytest

from runner_mcp import fabric_repository_mirror_activation as subject
from runner_mcp.iit_source_manifest import (
    AIFORDABLE_REPOSITORY,
    first_iit_source_manifest,
    first_iit_source_manifest_json,
)


class Safety:
    def __init__(self):
        self.calls = []

    def assert_action_allowed(self, action):
        self.calls.append(action)


def configure(monkeypatch, tmp_path: Path):
    storage = tmp_path / "runner-data" / "runner-fabric" / "f34"
    inventory = storage / "inventory"
    mirrors = storage / "mirrors"
    inventory.mkdir(parents=True, mode=0o700)
    mirrors.mkdir(mode=0o700)
    for path in (
        tmp_path / "runner-data" / "runner-fabric",
        storage,
        inventory,
        mirrors,
    ):
        os.chmod(path, 0o700)

    config_dir = tmp_path / "config"
    config_dir.mkdir(mode=0o700)
    env_file = config_dir / "runner-mcp.env"
    token = "ghp_" + "x" * 40
    env_file.write_text(
        "RUNNER_MCP_BEARER_TOKEN='existing-secret'\n",
        encoding="utf-8",
    )
    os.chmod(env_file, 0o600)

    monkeypatch.setattr(subject, "_STORAGE_NAMESPACE", storage)
    monkeypatch.setattr(subject, "_INVENTORY_ROOT", inventory)
    monkeypatch.setattr(subject, "_MIRROR_ROOT", mirrors)
    monkeypatch.setattr(
        subject,
        "_ENV_BINDINGS",
        {
            "RUNNER_FABRIC_REPOSITORY_MIRROR_INVENTORY_ROOT": inventory,
            "RUNNER_FABRIC_REPOSITORY_MIRROR_ROOT": mirrors,
        },
    )
    return config_dir, token


def test_activation_persists_exact_private_bindings(monkeypatch, tmp_path):
    config_dir, token = configure(monkeypatch, tmp_path)
    environment = {"GITHUB_TOKEN": token}
    safety = Safety()

    result = subject.FabricRepositoryMirrorActivator(
        safety=safety,
        environment=environment,
        config_dir=config_dir,
        github_token=token,
    ).activate()

    assert result == {
        "schemaVersion": "runner-mcp/fabric-repository-mirror-activation/v1",
        "activated": True,
        "storageReady": True,
        "desiredStateBound": True,
        "credentialBindingPresent": True,
        "serviceBindingReady": True,
        "mutationScope": "repository-mirror-activation",
        "reconcileTriggered": False,
    }
    assert token not in json.dumps(result)
    assert len(safety.calls) == 1

    private_dir = config_dir / "repository-mirrors"
    desired = private_dir / "managed-repositories.v1.json"
    git_config = private_dir / "gitconfig"
    assert desired.stat().st_mode & 0o777 == 0o600
    assert git_config.stat().st_mode & 0o777 == 0o600
    payload = json.loads(desired.read_text(encoding="utf-8"))
    assert payload["schemaVersion"] == "runner.fabric/managed-repositories/v1"
    assert len(payload["repositories"]) == 11
    assert token not in desired.read_text(encoding="utf-8")
    assert token not in (config_dir / "runner-mcp.env").read_text(encoding="utf-8")

    env_text = (config_dir / "runner-mcp.env").read_text(encoding="utf-8")
    for key in (
        "RUNNER_FABRIC_REPOSITORY_MIRROR_INVENTORY_ROOT",
        "RUNNER_FABRIC_REPOSITORY_MIRROR_ROOT",
        "RUNNER_FABRIC_MANAGED_REPOSITORIES_FILE",
        "RUNNER_FABRIC_REPOSITORY_MIRROR_GIT_CONFIG",
    ):
        assert key in env_text
        assert key in environment


def test_activation_is_idempotent(monkeypatch, tmp_path):
    config_dir, token = configure(monkeypatch, tmp_path)
    environment = {}
    activator = subject.FabricRepositoryMirrorActivator(
        safety=Safety(),
        environment=environment,
        config_dir=config_dir,
        github_token=token,
    )

    first = activator.activate()
    before = (config_dir / "runner-mcp.env").read_bytes()
    second = activator.activate()
    after = (config_dir / "runner-mcp.env").read_bytes()

    assert first["activated"] is True
    assert second["activated"] is True
    assert before == after


def test_activation_requires_existing_github_credential(monkeypatch, tmp_path):
    config_dir, _ = configure(monkeypatch, tmp_path)

    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match="github-credential-binding-unavailable",
    ):
        subject.FabricRepositoryMirrorActivator(
            safety=Safety(),
            environment={},
            config_dir=config_dir,
            github_token=None,
        ).activate()


def test_activation_rejects_broad_storage_permissions(monkeypatch, tmp_path):
    config_dir, token = configure(monkeypatch, tmp_path)
    os.chmod(subject._MIRROR_ROOT, 0o755)

    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match="private-directory-unsafe",
    ):
        subject.FabricRepositoryMirrorActivator(
            safety=Safety(),
            environment={},
            config_dir=config_dir,
            github_token=token,
        ).activate()


def test_missing_envfile_cannot_leave_partial_mirror_activation(monkeypatch, tmp_path):
    """Een ontbrekend bestaand EnvFile stopt vóór de eerste nieuwe map of sleutel."""
    config_dir, token = configure(monkeypatch, tmp_path)
    (config_dir / "runner-mcp.env").unlink()
    environment = {"PRESERVED": "yes"}

    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match="private-file-unavailable",
    ):
        subject.FabricRepositoryMirrorActivator(
            safety=Safety(),
            environment=environment,
            config_dir=config_dir,
            github_token=token,
        ).activate()

    assert not (config_dir / "repository-mirrors").exists()
    assert environment == {"PRESERVED": "yes"}


def test_unsafe_existing_gitconfig_does_not_write_desired_state(
    monkeypatch, tmp_path,
):
    """Een onveilig bestaand credentialbestand mag geen halve configuratie geven."""
    config_dir, token = configure(monkeypatch, tmp_path)
    private_dir = config_dir / "repository-mirrors"
    private_dir.mkdir(mode=0o700)
    git_config = private_dir / "gitconfig"
    git_config.write_text("existing-value\n", encoding="utf-8")
    git_config.chmod(0o644)
    previous_env = (config_dir / "runner-mcp.env").read_bytes()
    environment = {}

    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match="private-file-unsafe",
    ):
        subject.FabricRepositoryMirrorActivator(
            safety=Safety(),
            environment=environment,
            config_dir=config_dir,
            github_token=token,
        ).activate()

    assert git_config.read_text(encoding="utf-8") == "existing-value\n"
    assert not (private_dir / "managed-repositories.v1.json").exists()
    assert (config_dir / "runner-mcp.env").read_bytes() == previous_env
    assert environment == {}


def test_symlinked_desired_state_is_rejected_before_credential_write(
    monkeypatch, tmp_path,
):
    """Een bestaande omleiding van de gewenste toestand blijft onaangeraakt."""
    config_dir, token = configure(monkeypatch, tmp_path)
    private_dir = config_dir / "repository-mirrors"
    private_dir.mkdir(mode=0o700)
    outside = tmp_path / "outside.json"
    outside.write_text("{}\n", encoding="utf-8")
    outside.chmod(0o600)
    (private_dir / "managed-repositories.v1.json").symlink_to(outside)

    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match="private-file-unsafe",
    ):
        subject.FabricRepositoryMirrorActivator(
            safety=Safety(),
            environment={},
            config_dir=config_dir,
            github_token=token,
        ).activate()

    assert outside.read_text(encoding="utf-8") == "{}\n"
    assert not (private_dir / "gitconfig").exists()


@pytest.mark.parametrize("failure_phase", ["credential", "envfile"])
def test_interrupted_activation_can_retry_with_previous_env_untouched(
    monkeypatch, tmp_path, failure_phase,
):
    """Een gedeeltelijke eigen activatie mag herstartbaar zijn zonder tweede dienst."""
    config_dir, token = configure(monkeypatch, tmp_path)
    original_env = (config_dir / "runner-mcp.env").read_bytes()
    environment = {"PRESERVED": "yes"}
    activator = subject.FabricRepositoryMirrorActivator(
        safety=Safety(),
        environment=environment,
        config_dir=config_dir,
        github_token=token,
    )
    original_write = subject._write_private_exact
    original_merge = subject._merge_private_env

    def interrupt_credential(path, content):
        if path.name == "gitconfig":
            raise subject.FabricRepositoryMirrorActivationError(
                "synthetic-credential-interruption"
            )
        original_write(path, content)

    def interrupt_envfile(path, updates):
        raise subject.FabricRepositoryMirrorActivationError(
            "synthetic-envfile-interruption"
        )

    if failure_phase == "credential":
        monkeypatch.setattr(subject, "_write_private_exact", interrupt_credential)
    else:
        monkeypatch.setattr(subject, "_merge_private_env", interrupt_envfile)

    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match=f"synthetic-{failure_phase}-interruption",
    ):
        activator.activate()

    private_dir = config_dir / "repository-mirrors"
    assert not private_dir.exists()
    assert (config_dir / "runner-mcp.env").read_bytes() == original_env
    assert environment == {"PRESERVED": "yes"}

    monkeypatch.setattr(subject, "_write_private_exact", original_write)
    monkeypatch.setattr(subject, "_merge_private_env", original_merge)
    result = activator.activate()

    assert result["activated"] is True
    assert result["reconcileTriggered"] is False
    assert token not in json.dumps(result)
    assert (private_dir / "gitconfig").stat().st_mode & 0o777 == 0o600
    assert (private_dir / "managed-repositories.v1.json").stat().st_mode & 0o777 == 0o600
    assert environment["PRESERVED"] == "yes"
    assert "RUNNER_FABRIC_REPOSITORY_MIRROR_GIT_CONFIG" in environment
    assert "RUNNER_FABRIC_MANAGED_REPOSITORIES_FILE" in environment



def test_failed_reactivation_restores_original_private_bytes(monkeypatch, tmp_path):
    """An interrupted token refresh preserves the previous credential and EnvFile."""
    config_dir, token = configure(monkeypatch, tmp_path)
    actor = subject.FabricRepositoryMirrorActivator(
        safety=Safety(), environment={}, config_dir=config_dir, github_token=token,
    )
    actor.activate()
    private_dir = config_dir / "repository-mirrors"
    env_file = config_dir / "runner-mcp.env"
    # Include CRLF preimage to check rollback is byte-exact.
    env_file.write_bytes(env_file.read_bytes().replace(b"\n", b"\r\n"))
    originals = {
        path: path.read_bytes()
        for path in (
            private_dir / "managed-repositories.v1.json",
            private_dir / "gitconfig",
            env_file,
        )
    }
    other_token = "ghp_" + "y" * 40
    new_env = {"PRESERVED": "yes"}
    refreshed = subject.FabricRepositoryMirrorActivator(
        safety=Safety(), environment=new_env, config_dir=config_dir,
        github_token=other_token,
    )
    original_merge = subject._merge_private_env

    def fail_after_env_write(path, updates):
        original_merge(path, updates)
        raise subject.FabricRepositoryMirrorActivationError(
            "synthetic-postwrite-interruption"
        )

    monkeypatch.setattr(subject, "_merge_private_env", fail_after_env_write)
    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match="synthetic-postwrite-interruption",
    ):
        refreshed.activate()

    assert all(path.read_bytes() == prior for path, prior in originals.items())
    assert other_token not in (private_dir / "gitconfig").read_text(encoding="utf-8")
    assert new_env == {"PRESERVED": "yes"}
    monkeypatch.setattr(subject, "_merge_private_env", original_merge)
    assert refreshed.activate()["activated"] is True


def test_hard_interruption_remains_retryable_without_atomicity(
    monkeypatch, tmp_path,
):
    """An unhandled hard stop can leave staging; a fixed-scope retry repairs it."""
    config_dir, token = configure(monkeypatch, tmp_path)
    actor = subject.FabricRepositoryMirrorActivator(
        safety=Safety(), environment={}, config_dir=config_dir, github_token=token,
    )
    original_write = subject._write_private_exact

    def hard_interrupt(path, content):
        if path.name == "gitconfig":
            raise KeyboardInterrupt()
        return original_write(path, content)

    monkeypatch.setattr(subject, "_write_private_exact", hard_interrupt)
    with pytest.raises(KeyboardInterrupt):
        actor.activate()

    private_dir = config_dir / "repository-mirrors"
    desired_file = private_dir / "managed-repositories.v1.json"
    assert desired_file.is_file()
    assert not (private_dir / "gitconfig").exists()
    assert b"RUNNER_FABRIC_MANAGED_REPOSITORIES_FILE" not in (
        config_dir / "runner-mcp.env"
    ).read_bytes()
    monkeypatch.setattr(subject, "_write_private_exact", original_write)
    assert actor.activate()["activated"] is True
    assert len(json.loads(desired_file.read_text())["repositories"]) == 11


def test_failed_atomic_credential_write_removes_temporary_file(
    monkeypatch, tmp_path,
):
    """Een mislukte rename laat geen tijdelijk bestand of env-mutatie achter."""
    config_dir, token = configure(monkeypatch, tmp_path)
    previous_env = (config_dir / "runner-mcp.env").read_bytes()
    environment = {}
    actual_replace = subject.os.replace

    def deny_gitconfig_replace(source, destination):
        if Path(destination).name == "gitconfig":
            raise OSError("sensitive-private-path")
        return actual_replace(source, destination)

    monkeypatch.setattr(subject.os, "replace", deny_gitconfig_replace)
    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match="private-file-write-failed",
    ) as failure:
        subject.FabricRepositoryMirrorActivator(
            safety=Safety(),
            environment=environment,
            config_dir=config_dir,
            github_token=token,
        ).activate()

    private_dir = config_dir / "repository-mirrors"
    assert not (private_dir / "gitconfig").exists()
    assert not list(private_dir.glob(".incoming-*"))
    assert (config_dir / "runner-mcp.env").read_bytes() == previous_env
    assert environment == {}
    assert "sensitive-private-path" not in str(failure.value)
    assert token not in str(failure.value)



def test_first_iit_source_refuses_legacy_f34_storage_before_any_write(
    monkeypatch, tmp_path,
):
    config_dir, token = configure(monkeypatch, tmp_path)
    environment = {"PRESERVED": "yes"}
    safety = Safety()
    actor = subject.FabricRepositoryMirrorActivator(
        safety=safety, environment=environment, config_dir=config_dir,
        github_token=token,
    )
    prior_env = (config_dir / "runner-mcp.env").read_bytes()
    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match="iit-storage-binding-unqualified",
    ):
        actor.activate(first_iit_source_only=True)
    assert safety.calls == []
    assert environment == {"PRESERVED": "yes"}
    assert (config_dir / "runner-mcp.env").read_bytes() == prior_env
    assert not (config_dir / "repository-mirrors").exists()


def test_first_iit_manifest_is_one_source_without_legacy_storage(tmp_path):
    result = first_iit_source_manifest()
    content = first_iit_source_manifest_json()
    assert result == json.loads(content)
    assert result["schemaVersion"] == "runner.fabric/managed-repositories/v1"
    assert result["repositories"] == [{
        "provider": "github",
        "repository": AIFORDABLE_REPOSITORY,
        "defaultBranch": "main",
        "backupPolicy": "source.standard",
        "restorePolicy": "source.standard",
    }]
    assert "f34" not in content.lower()
    assert "runner-data" not in content.lower()
    assert "credential" not in content.lower()
    assert not list(tmp_path.iterdir())


def test_first_iit_source_denies_existing_full_set_without_writes(
    monkeypatch, tmp_path,
):
    config_dir, token = configure(monkeypatch, tmp_path)
    environment = {"PRESERVED": "yes"}
    actor = subject.FabricRepositoryMirrorActivator(
        safety=Safety(),
        environment=environment,
        config_dir=config_dir,
        github_token=token,
    )
    actor.activate()
    private = config_dir / "repository-mirrors"
    desired = private / "managed-repositories.v1.json"
    env = config_dir / "runner-mcp.env"
    full_desired = desired.read_bytes()
    previous_env = env.read_bytes()
    previous_credentials = (private / "gitconfig").read_bytes()

    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match="iit-storage-binding-unqualified",
    ):
        actor.activate(first_iit_source_only=True)

    assert json.loads(desired.read_text(encoding="utf-8"))["repositories"]
    assert len(json.loads(desired.read_text(encoding="utf-8"))["repositories"]) == 11
    assert desired.read_bytes() == full_desired
    assert env.read_bytes() == previous_env
    assert (private / "gitconfig").read_bytes() == previous_credentials
    assert environment["PRESERVED"] == "yes"


@pytest.mark.parametrize("invalid", [None, 1, "true", [], {}])
def test_first_iit_activation_rejects_non_boolean_scope(
    monkeypatch, tmp_path, invalid,
):
    config_dir, token = configure(monkeypatch, tmp_path)
    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match="mirror-activation-scope-invalid",
    ):
        subject.FabricRepositoryMirrorActivator(
            safety=Safety(),
            environment={},
            config_dir=config_dir,
            github_token=token,
        ).activate(first_iit_source_only=invalid)
    assert not (config_dir / "repository-mirrors").exists()


def test_existing_one_source_state_never_expands_via_legacy_default(
    monkeypatch, tmp_path,
):
    config_dir, token = configure(monkeypatch, tmp_path)
    environment = {"PRESERVED": "yes"}
    actor = subject.FabricRepositoryMirrorActivator(
        safety=Safety(), environment=environment,
        config_dir=config_dir, github_token=token,
    )
    private = config_dir / "repository-mirrors"
    private.mkdir(mode=0o700)
    desired = private / "managed-repositories.v1.json"
    desired.write_text(first_iit_source_manifest_json(), encoding="utf-8")
    desired.chmod(0o600)
    previous_state = desired.read_bytes()
    previous_env = (config_dir / "runner-mcp.env").read_bytes()
    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match="mirror-activation-existing-scope-conflict",
    ):
        actor.activate()
    assert desired.read_bytes() == previous_state
    assert len(json.loads(desired.read_text(encoding="utf-8"))["repositories"]) == 1
    assert not (private / "gitconfig").exists()
    assert (config_dir / "runner-mcp.env").read_bytes() == previous_env
    assert environment == {"PRESERVED": "yes"}


@pytest.mark.parametrize(
    "unexpected",
    [
        "{}\n",
        json.dumps(
            {
                "schemaVersion": subject._DESIRED_STATE["schemaVersion"],
                "repositories": subject._DESIRED_STATE["repositories"][:-1],
            },
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
        ) + "\n",
    ],
    ids=["unrecognized-json", "ten-repositories"],
)
def test_full_activation_preserves_unknown_existing_scope_before_writes(
    monkeypatch, tmp_path, unexpected,
):
    """Een afwijkende bestaande set mag niet stilzwijgend elf repo's worden."""
    config_dir, token = configure(monkeypatch, tmp_path)
    private_dir = config_dir / "repository-mirrors"
    private_dir.mkdir(mode=0o700)
    desired = private_dir / "managed-repositories.v1.json"
    desired.write_text(unexpected, encoding="utf-8")
    desired.chmod(0o600)
    env_file = config_dir / "runner-mcp.env"
    prior_env = env_file.read_bytes()
    prior_desired = desired.read_bytes()
    environment = {"PRESERVED": "yes"}

    with pytest.raises(
        subject.FabricRepositoryMirrorActivationError,
        match="mirror-activation-existing-scope-conflict",
    ):
        subject.FabricRepositoryMirrorActivator(
            safety=Safety(),
            environment=environment,
            config_dir=config_dir,
            github_token=token,
        ).activate()

    assert desired.read_bytes() == prior_desired
    assert env_file.read_bytes() == prior_env
    assert not (private_dir / "gitconfig").exists()
    assert environment == {"PRESERVED": "yes"}
