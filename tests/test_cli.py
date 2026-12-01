"""Tests for the command-line interface."""

from importlib.metadata import version
from typing import cast
from unittest.mock import AsyncMock, MagicMock

import pytest
from typer.testing import CliRunner

from op_find_item import cli as cli_module
from op_find_item.models import ConsoleOutputConfiguration, JSONOutputConfiguration, OutputFormat, SearchFilter


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner(
        env={
            "NO_COLOR": "1",
            "TERM": "dumb",
            "COLUMNS": "200",
        },
    )


def test_main_parses_options_and_arguments(runner, monkeypatch):
    mock_cli = AsyncMock()
    monkeypatch.setattr(cli_module, "cli", mock_cli)

    result = runner.invoke(
        cli_module.app,
        [
            "--account-name",
            "user@example.com",
            "--ignore-case",
            "--include-link",
            "--field",
            "password",
            "--field",
            "username",
            "--vault",
            "Personal",
            "--output-format",
            "json",
            "needle",
        ],
    )

    assert result.exit_code == 0, result.output
    mock_cli.assert_awaited_once_with(
        account_name="user@example.com",
        term="needle",
        ignore_case=True,
        include_link=True,
        field=["password", "username"],
        vault=["Personal"],
        output_format=OutputFormat.JSON,
    )


def test_main_reads_account_name_from_environment(runner, monkeypatch):
    mock_cli = AsyncMock()
    monkeypatch.setattr(cli_module, "cli", mock_cli)

    result = runner.invoke(cli_module.app, ["needle"], env={"OP_ACCOUNT_NAME": "user@example.com"})

    assert result.exit_code == 0, result.output
    mock_cli.assert_awaited_once_with(
        account_name="user@example.com",
        term="needle",
        ignore_case=False,
        include_link=False,
        field=None,
        vault=None,
        output_format=OutputFormat.CONSOLE,
    )


def test_main_requires_account_name(runner):
    result = runner.invoke(cli_module.app, ["needle"], env={})

    assert result.exit_code == 2
    assert "Missing option '--account-name'" in result.output


def test_version_option_prints_package_version_without_required_arguments(runner):
    result = runner.invoke(cli_module.app, ["--version"], env={})

    assert result.exit_code == 0, result.output
    assert result.output.strip() == version("op-find-item")


@pytest.mark.parametrize(
    ("sdk_error", "expected_message"),
    [
        (
            "Account not found",
            "Authentication failed, the specified 1Password account name is not valid. Be aware account names are "
            "case-sensitive",
        ),
        ("Denied authorization for SDK client", "Authentication failed, authorization was denied."),
        (
            "desktop app connection channel is closed. Make sure Settings > Developer > Integrate with other apps "
            "is "
            "enabled, or contact 1Password support",
            "Error finding 1Password.  Please check that the 1Password desktop app is installed and Settings > "
            "Developer "
            '> "Integrate with 1Password SDKs" is enabled.',
        ),
    ],
)
def test_main_handles_authentication_failures(runner, monkeypatch, sdk_error, expected_message):
    error = f"An error occurred when processing SDK request: Error {{ msg: {sdk_error}, inner: None }}"
    mock_cli = AsyncMock(side_effect=Exception(error))
    monkeypatch.setattr(cli_module, "cli", mock_cli)

    result = runner.invoke(
        cli_module.app,
        ["--account-name", "notreal", "needle"],
    )

    assert result.exit_code == 1
    assert result.stderr.strip() == expected_message


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("output_format", "expected_type"),
    [
        (OutputFormat.CONSOLE, ConsoleOutputConfiguration),
        (OutputFormat.JSON, JSONOutputConfiguration),
    ],
)
async def test_cli_initializes_output_and_search(
    monkeypatch,
    output_format,
    expected_type,
):
    client = MagicMock()
    init_client = AsyncMock(return_value=client)
    find = AsyncMock()
    monkeypatch.setattr(cli_module.utils, "find", find)

    await cli_module.cli(
        account_name="user@example.com",
        term="needle",
        ignore_case=True,
        include_link=True,
        field=["password"],
        vault=["Personal"],
        output_format=output_format,
        client_factory=init_client,
    )

    init_client.assert_awaited_once_with("user@example.com")
    find.assert_awaited_once()
    assert find.await_args is not None
    call = find.await_args.kwargs
    assert call["client"] is client
    assert call["term"] == "needle"
    assert call["search_filter"] == SearchFilter(
        ignore_case=True,
        fields=frozenset({"password"}),
        vaults=frozenset({"Personal"}),
    )
    assert isinstance(call["output_config"], expected_type)
    assert call["output_config"].include_link is True


@pytest.mark.asyncio
async def test_cli_rejects_unsupported_output_format(monkeypatch):
    with pytest.raises(cli_module.UnsupportedOperation, match="Unsupported output format"):
        await cli_module.cli(
            account_name="user@example.com",
            term="needle",
            ignore_case=False,
            include_link=False,
            field=None,
            vault=None,
            output_format=cast(OutputFormat, MagicMock()),
            client_factory=AsyncMock(return_value=MagicMock()),
        )
