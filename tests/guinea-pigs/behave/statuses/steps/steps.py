from behave import *

use_step_matcher("re")


@given("I like BDD")
def step_impl(context):
    """
    :type context: behave.runner.Context
    """
    raise RuntimeError("Failed step")


@given("an assertion fails")
def step_fails(context):
    assert False, "Intentional failure"


@then("the next step runs")
def step_passes(context):
    pass
