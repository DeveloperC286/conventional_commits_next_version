import json
import re

from assertions import (
    assert_command_successful,
    assert_command_unsuccessful,
    assert_error_contains,
    assert_error_equals,
    assert_error_matches_regex,
    assert_next_version,
    assert_no_errors,
    assert_no_output,
)
from behave import then
from utilities import execute_conventional_commits_next_version


@then('the returned version should be "{expected_next_version}".')
def assert_returned_and_expected_next_version(context, expected_next_version):
    # When
    result = execute_conventional_commits_next_version(context)

    # Then
    assert_no_errors(result)
    assert_command_successful(result)
    assert_next_version(result, expected_next_version)


@then('the returned JSON should give the next version as "{expected_next_version}".')
def assert_json_next_version(context, expected_next_version):
    result = execute_conventional_commits_next_version(context)

    assert_command_successful(result)
    assert_no_errors(result)
    assert json.loads(result.stdout) == {"next_version": expected_next_version}, result.stdout


@then('the output format "{output}" is rejected.')
def assert_invalid_output_format(context, output):
    result = execute_conventional_commits_next_version(context)

    assert_no_output(result)
    assert result.exit_code == 2, result.stderr
    assert_error_contains(result, f"invalid value '{output}' for '--output <FORMAT>'")


@then('the current version assertion passes.')
def assert_current_version_assertion_passes(context):
    # When
    result = execute_conventional_commits_next_version(context)

    # Then
    assert_no_output(result)
    assert_no_errors(result)
    assert_command_successful(result)


@then('the current version assertion fails.')
def assert_current_version_assertion_fails(context):
    # When
    result = execute_conventional_commits_next_version(context)

    # Then
    assert_no_output(result)
    assert_command_unsuccessful(result)
    return result


@then('their is a could not find commit hash "{commit_hash}" error.')
def assert_could_not_find_commit_hash_error(context, commit_hash):
    # Given
    could_not_find_commit_hash_error = f"Can not find a commit with the hash '{commit_hash}'.\n"  # fmt: off

    # When
    result = execute_conventional_commits_next_version(context)

    # Then
    assert_no_output(result)
    assert_command_unsuccessful(result)
    assert_error_contains(result, could_not_find_commit_hash_error)


@then('their is a could not find reference "{reference}" error.')
def assert_could_not_find_reference_error(context, reference):
    # Given
    could_not_find_reference_error = f"Could not find a reference with the name \"{reference}\".\n"  # fmt: off

    # When/Then
    result = assert_current_version_assertion_fails(context)

    # Then
    assert_error_contains(result, could_not_find_reference_error)


@then('their is a could not find shortened commit hash "{shortened_commit_hash}" error.')
def assert_could_not_find_shortened_commit_hash_error(context, shortened_commit_hash):
    # Given
    could_not_find_shortened_commit_hash_error = f"No commit hashes start with the provided short commit hash \"{shortened_commit_hash}\".\n"  # fmt: off

    # When/Then
    result = assert_current_version_assertion_fails(context)

    # Then
    assert_error_contains(result, could_not_find_shortened_commit_hash_error)


@then('their is a ambiguous shortened commit hash "{shortened_commit_hash}" error.')
def assert_ambiguous_shortened_commit_hash_error(context, shortened_commit_hash):
    # Given
    ambiguous_shortened_commit_hash_error = re.compile(f"^ ERROR conventional_commits_next_version > Could not find a reference with the name \"{shortened_commit_hash}\".\n\nCaused by:\n    Ambiguous short commit hash, the commit hashes [[]({shortened_commit_hash}[a-f0-9]*(, )?)*[]] all start with the provided short commit hash \"{shortened_commit_hash}\".\n$")  # fmt: off

    # When/Then
    result = assert_current_version_assertion_fails(context)

    # Then
    assert_error_matches_regex(result, ambiguous_shortened_commit_hash_error)


@then('their is a all commits filtered out by the --monorepo path prefixes "{monorepo}" error.')
def assert_all_commits_filtered_out_error(context, monorepo):
    # Given
    all_commits_filtered_out_error = re.compile(f"^ ERROR conventional_commits_next_version > All [0-9]+ Git commits within the provided range were filtered out, none alter files starting with any of the provided --monorepo path prefixes [[]\"{re.escape(monorepo)}\"[]].\n")  # fmt: off

    # When/Then
    result = assert_current_version_assertion_fails(context)

    # Then
    assert_error_matches_regex(result, all_commits_filtered_out_error)


@then('their is a missing from argument error.')
def assert_missing_from_argument_error(context):
    # Given
    missing_from_argument_error = "error: the following required arguments were not provided:\n  <FROM>\n\nUsage: conventional_commits_next_version --from-version <FROM_VERSION> <FROM>\n\nFor more information, try '--help'.\n"

    # When/Then
    result = assert_current_version_assertion_fails(context)

    # Then
    assert_error_equals(result, missing_from_argument_error)
