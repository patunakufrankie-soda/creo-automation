from process_cards.schemas import ProcessCardContent


class PydanticAIProcessCardClient:
    """
    Reserved adapter for the future PydanticAI integration.

    When you are ready to learn and wire it in, this class can own the Agent,
    prompt, model settings, and structured output call. Keep returning
    ProcessCardContent so the rest of the app does not need to change.
    """

    def generate_process_card(self, payload) -> ProcessCardContent:
        raise NotImplementedError(
            "Wire a PydanticAI Agent here and return ProcessCardContent."
        )
