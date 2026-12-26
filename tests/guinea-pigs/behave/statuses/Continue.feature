Feature: Continue

  Scenario: Failure
    Given an assertion fails
    Then the next step runs

  Scenario: Following scenario
    Then the next step runs
