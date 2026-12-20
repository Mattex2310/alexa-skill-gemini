import os
from google import genai
from ask_sdk_core.skill_builder import SkillBuilder
from ask_sdk_core.dispatch_components import AbstractRequestHandler, AbstractExceptionHandler
from ask_sdk_core.utils import is_request_type, is_intent_name

client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

class LaunchRequestHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_request_type("LaunchRequest")(handler_input)

    def handle(self, handler_input):
        speak_output = "Ciao! Sono Gemini. Cosa vuoi chiedermi?"
        return (
            handler_input.response_builder
                .speak(speak_output)
                .ask(speak_output)
                .response
        )

class ChatIntentHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_intent_name("ChatIntent")(handler_input)

    def handle(self, handler_input):
        slots = handler_input.request_envelope.request.intent.slots
        query = slots["query"].value if slots and "query" in slots and slots["query"].value else None

        if not query:
            speak_output = "Non ho capito la domanda, puoi ripeterla?"
            return handler_input.response_builder.speak(speak_output).ask(speak_output).response

        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"Rispondi in italiano in modo chiaro, naturale e conciso (massimo 3 frasi) per un assistente vocale: {query}"
            )
            speak_output = response.text
        except Exception as e:
            print("Errore Gemini:", e)
            speak_output = "Si è verificato un problema nel contattare Gemini."

        return (
            handler_input.response_builder
                .speak(speak_output)
                .ask("Vuoi chiedermi qualcos'altro?")
                .response
        )

class CancelOrStopIntentHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return (is_intent_name("AMAZON.CancelIntent")(handler_input) or
                is_intent_name("AMAZON.StopIntent")(handler_input))

    def handle(self, handler_input):
        return handler_input.response_builder.speak("A presto!").response

class CatchAllExceptionHandler(AbstractExceptionHandler):
    def can_handle(self, handler_input, exception):
        return True

    def handle(self, handler_input, exception):
        print("Errore Alexa:", exception)
        speak_output = "Scusa, ho avuto un errore tecnico. Riprova."
        return handler_input.response_builder.speak(speak_output).ask(speak_output).response

sb = SkillBuilder()
sb.add_request_handler(LaunchRequestHandler())
sb.add_request_handler(ChatIntentHandler())
sb.add_request_handler(CancelOrStopIntentHandler())
sb.add_exception_handler(CatchAllExceptionHandler())

lambda_handler = sb.lambda_handler()
