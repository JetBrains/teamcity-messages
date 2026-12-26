from behave.model import Scenario


def before_all(context):
    if context.config.userdata.get("continue_after_failed_step") == "yes":
        Scenario.continue_after_failed_step = True
