from project_28_multilingual_speech_pipeline.language import script_profile
def test_script_profile_does_not_claim_language_detection():
 assert script_profile("ሰላም")["script"]=="ethiopic"
 assert script_profile("Hello")["script"]=="latin"
 assert script_profile("ሰላም hello")["script"]=="mixed"
 assert script_profile("ሰላም")["language_identified"] is False
