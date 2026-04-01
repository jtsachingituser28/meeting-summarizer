import pyttsx3
import os

MEETING_SCRIPT = """
Good morning everyone. Let's get started with our weekly project sync.
Sarah, can you give us an update on the frontend progress?
Sure. We have completed the login and dashboard modules.
The user profile page is about 70 percent done.
I should have it finished by Friday.
However, we are blocked on the API integration because the backend endpoints are not ready yet.
Got it. Mike, what is the status on the backend API?
We had some issues with the database migration last week, but those are resolved now.
I will have the user profile and settings endpoints ready by Wednesday.
The payment API will take a bit longer, probably by next Monday.
That is fine. Sarah, once Mike delivers the endpoints on Wednesday, can you prioritize the API integration?
Absolutely. I will start the integration work on Thursday.
Great. Now let's talk about the upcoming client demo.
We need to prepare a presentation deck.
Lisa, can you please handle that? The demo is scheduled for next Friday.
Sure, I will start working on the slides tomorrow.
Perfect. One more thing. We need to finalize the testing plan.
Mike, please coordinate with the QA team and make sure we have test cases ready before the demo.
This is urgent because the client specifically asked about our testing coverage.
I will set up a meeting with QA today. We should have the test plan finalized by Thursday.
Action item for everyone. Please review the project documentation and update your sections by end of week.
Alright, let's wrap up. Thanks everyone!
"""

os.makedirs("sample", exist_ok=True)
engine = pyttsx3.init()
engine.setProperty("rate", 150)
engine.setProperty("volume", 0.9)
print("Generating audio... (30-60 seconds)")
engine.save_to_file(MEETING_SCRIPT, "sample/sample_meeting.wav")
engine.runAndWait()
print("Done! File: sample/sample_meeting.wav")
