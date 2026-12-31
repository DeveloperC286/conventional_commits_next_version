Feature: The output format can be selected without changing the version calculation.


  Scenario: Return the next version as JSON for a Git range.
    Given the repository "https://github.com/yargs/yargs.git" is cloned and checked out at the commit "95a4a0ac573cfe158e6e4bc8c8682ebd1644a198".
    When calculating from the "v16.0.3".
    And the argument --from-version is provided as "v16.0.3".
    And the argument --output is provided as "json".
    Then the returned JSON should give the next version as "16.0.5".


  Scenario Outline: Return the next version as JSON for a commit message.
    Given the context and environment are reset.
    When the argument --from-version is provided as "<from_version>".
    And the argument --output is provided as "json".
    And calculating the "<commit_message>".
    Then the returned JSON should give the next version as "<expected_version>".


    Examples:
      | from_version     | commit_message       | expected_version |
      | 1.2.3            | "fix: correct a tag" | 1.2.4            |
      | v1.2.3-rc.1+ci.5 | "docs: add examples" | 1.2.3-rc.1+ci.5  |


  Scenario: Explicit text output matches the default.
    Given the context and environment are reset.
    When the argument --from-version is provided as "1.2.3".
    And the argument --output is provided as "text".
    And calculating the "fix: correct a tag".
    Then the returned version should be "1.2.4".


  Scenario: A current version assertion still produces no output.
    Given the context and environment are reset.
    When the argument --from-version is provided as "1.2.3".
    And the argument --current-version is provided as "1.2.4".
    And the argument --output is provided as "json".
    And calculating the "fix: correct a tag".
    Then the current version assertion passes.


  Scenario: Reject an unknown output format.
    Given the context and environment are reset.
    When the argument --from-version is provided as "1.2.3".
    And the argument --output is provided as "xml".
    And calculating the "fix: correct a tag".
    Then the output format "xml" is rejected.
