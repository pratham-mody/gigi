# Gigi: Scenario Flows and Nonverbal Interaction Design

Team Compass (Group 1), I440/540 Human-Robot Interaction, Indiana University.
Prepared for the December 8, 2026 demonstration. (Markdown copy of the team's
design PDF, plus the implementation adjustments agreed afterwards at the end.)

## Purpose

Three connected social-practice scenarios. Each combines spoken dialogue with
purposeful facial animation and physical gestures. Gigi demonstrates a social
behavior, invites the student to respond, gives supportive feedback, and
explains the social convention behind the interaction.

## Design principles

- Teach social conventions, not just vocabulary or memorized phrases.
- Make gestures meaningful and connected to the dialogue.
- Treat pauses and mistakes as normal parts of conversation.
- Use greetings and goodbyes as natural parts of scenarios, not standalone exercises.
- Keep movement slow, smooth, and consistent with the robot's actual hardware.

## Gigi's expressive capabilities

| Component | Available behavior | Design use |
|---|---|---|
| Neck | Pans left and right; no vertical tilt. | Orienting toward the student, gentle head shake, looking around while thinking. |
| Torso | Pans left and right. | Turning toward the student, or slightly away when returning to idle. |
| Two shoulders | Raise and lower independently. | Wave-like movement, shrug, celebration. |
| LCD face | Sleeping, listening, thinking, speaking, happy, celebrating, nodding. | Visible attention, acknowledgment, emotional tone, feedback. |
| VL53L1X proximity sensor | Measures distance; wakes Gigi when someone approaches. | Presence detection; does not identify or track a person. |

Important limitation: Gigi demonstrates nonverbal behaviors but does not
recognize the student's gestures, facial expressions, or emotions.

---

## Scenario 1: Meeting and Talking to Someone New

Combines: meeting someone for the first time, meeting a neighbor, running into
a classmate, responding to "What's up?", handling awkward silences.

**Learning goal:** Help students initiate conversations, introduce themselves,
respond to informal greetings, keep up small talk, and recognize when a
conversation is naturally ending.

| Step | Dialogue / interaction | Gigi's nonverbal behavior | Social learning |
|---|---|---|---|
| 1. Student approaches | Gigi: "Hi! I'm Gigi. I don't think we've met before. What's your name?" | Sleeping to happy face; torso and neck turn toward student; one shoulder raises and lowers in a wave. | Acknowledging someone and greeting them in a friendly way. |
| 2. Introductions | Student: "I'm Alex." Gigi: "Nice to meet you, Alex! I'm Gigi." | Happy face and brief LCD nod; servos centered. | A smile and nod communicate friendliness and acknowledgment. |
| 3. Small talk | Gigi: "So, how's your day going?" Student: "Pretty good!" / "It's going well. How about you?" / "Not bad!" Gigi: "That's good! I've had a nice day too." | Listening face while student speaks; subtle LCD nod; neck oriented toward student. | Short answers and asking a question back keep a casual conversation going. |
| 4. Informal greeting | Gigi: "When a classmate says 'What's up?', what would you say?" Student: "Not much!" / "Nothing much, you?" / "Just heading to class!" Gigi: "'What's up?' is usually an informal way of saying hello. You don't have to explain everything you're doing." | Friendly expression, relaxed attentive posture; listening face during the response. | Informal greetings usually expect a brief, casual response. |
| 5. Awkward silence | Gigi pauses, then: "Sometimes conversations have little pauses. That's completely normal! You can ask a simple question to keep things going. What do you like doing around campus?" Student: "I like going to the library." Gigi: "That's nice! Do you have a favorite place to study?" | Thinking face; slow neck pan to one side and back; then gentle smile. | Pauses are normal. Follow-up questions help continue a conversation. |
| 6. Closing | Gigi: "It was nice meeting you, Alex! I'll see you around." Student: "Nice meeting you too! Bye!" | Happy face; one-shoulder goodbye wave; torso turns slightly away after the exchange. | "Nice talking to you" or "See you around" closes a conversation naturally. |

Response handling:

| Student response | Gigi's feedback |
|---|---|
| Gives a good introduction | "Nice! That's a friendly way to introduce yourself." |
| Only says their name | "That's a good start! You can also say 'Nice to meet you!'" |
| Gives a long answer to "What's up?" | "Good try! It's usually just a casual greeting, so a short answer is enough." |
| Remains silent | "No rush! You can start with something simple, like asking how someone's day is going." |
| Gives an unclear answer | Offer a hint or a short example answer; allow the student to retry. |

---

## Scenario 2: Asking for Help and Clarification

Combines: asking for directions on campus, approaching someone for help,
asking someone to repeat themselves, handling misunderstandings.

**Learning goal:** Help students feel comfortable approaching someone, asking
for assistance, listening to directions, and requesting clarification when
they do not understand.

| Step | Dialogue / interaction | Gigi's nonverbal behavior | Social learning |
|---|---|---|---|
| 1. Set the scene | Gigi: "Imagine you're on campus and you're trying to find the library. You see someone nearby. I'll be that person!" | Friendly face; torso and neck turn toward student; small one-arm wave. | A friendly expression and wave help start an interaction. |
| 2. Ask for directions | Gigi: "Hi there! Can I help you with something?" Student: "Hi! Could you tell me where the library is?" Gigi: "Of course! Walk straight ahead and turn left at the student center. The library will be on your right." | Listening face and subtle LCD nod while student speaks; neck centered. While speaking, neck slowly pans slightly to one side. | Attentive listening, and subtle movement while explaining. |
| 3. Request repetition | Gigi: "Does that make sense?" Student: "Sorry, could you repeat that?" Gigi: "Of course! No problem. Walk straight ahead, then turn left at the student center." | Gentle, understanding face; brief LCD nod; neck returns to center. | It's fine to ask someone to repeat rather than pretending to understand. |
| 4. Check understanding | Gigi: "So, which way do you turn at the student center?" Student: "Left!" Gigi: "Exactly! You've got it." | Happy face and both shoulders briefly raise. If incorrect: encouraging face and gentle shrug. | Positive feedback reinforces understanding; a shrug can accompany a supportive correction. |
| 5. Thanking someone | Student: "Thank you for your help!" Gigi: "You're welcome! Happy to help." | Happy face and brief LCD nod. | Saying "Thank you" shows appreciation. |
| 6. Closing | Gigi: "Good luck finding the library! Have a great day." Student: "Thanks, you too!" | Happy face and one-arm goodbye wave. | A friendly closing completes the help-seeking interaction. |

Response handling:

| Student response | Gigi's feedback |
|---|---|
| "Where is the library?" | "That works! You could also say 'Could you tell me where the library is?'" |
| "I don't understand." | "No problem! You can say 'Could you repeat that, please?'" |
| "What do you mean?" | "That's okay. Asking someone to clarify is completely normal." |
| No response | "Take your time. You can start by saying 'Excuse me!'" |

---

## Scenario 3: Making Plans and Socializing

Combines: making plans with a friend, suggesting activities, accepting or
declining invitations, agreeing on a time and place, ending a conversation.

**Learning goal:** Help students start social plans, express interest, accept
or politely decline invitations, and coordinate plans through a natural
back-and-forth conversation.

| Step | Dialogue / interaction | Gigi's nonverbal behavior | Social learning |
|---|---|---|---|
| 1. Start conversation | Gigi: "Imagine you've gotten to know a classmate, and you want to spend some time together outside class. Hey! How's your week going?" Student: "Pretty good! How about yours?" Gigi: "Going well! I was thinking about doing something fun this weekend." | Happy face; torso and neck turn toward student; listening face during the response. | An invitation can begin with casual conversation. |
| 2. Suggest activity | Gigi: "Would you like to grab coffee sometime?" Student: "Sure! That sounds fun." / "Yeah, I'd love to!" / "Maybe another time." | Friendly expression; slight shoulder raise while suggesting. | An inviting expression and gesture communicate friendliness. |
| 3A. Accept | Student: "Sure! That sounds fun." Gigi: "Great! Are you free on Saturday?" Student: "Yes, I'm free!" Gigi: "How about 2 PM?" Student: "That works for me!" Gigi: "Perfect! Let's meet at the campus coffee shop." | Happy face; both shoulders briefly raise; listening face and LCD nod during confirmation. | "That sounds fun" and "That works for me" are natural ways to accept. |
| 3B. Decline | Student: "Sorry, I can't this weekend." Gigi: "No worries! Maybe another time?" Student: "Sure, maybe next week!" Gigi: "Sounds good!" | Understanding expression; small, slow neck movement. No celebration or negative reaction. | A calm response shows that declining is acceptable. |
| 4. Confirm plans | Gigi: "So, when are we meeting?" Student: "Saturday at 2 PM!" Gigi: "Exactly! Saturday at 2 PM at the campus coffee shop. See you there!" Gigi explains: "Repeating the time and place helps make sure everyone understands the plan." | Happy face; brief LCD nod; small celebratory shoulder movement. | Repeating details confirms shared understanding. |
| 5. Closing | Gigi: "Looking forward to it! See you later!" Student: "See you!" | Happy face and one-arm goodbye wave. | A friendly goodbye closes the interaction. |

Response handling:

| Student response | Gigi's feedback |
|---|---|
| Accepts enthusiastically | "Great! Let's figure out when." |
| Says "Maybe" | "That's okay! You can ask about another day." |
| Politely declines | "No problem! It's okay to say no." |
| Doesn't suggest a time | "You could ask, 'What time works for you?'" |
| Gives an unclear response | Offer an example of how to respond naturally, then allow a retry. |

---

## Reusable nonverbal behavior library

| Behavior | Implementation | When to use |
|---|---|---|
| Happy / friendly | Smiling LCD face. | Greeting, introductions, accepting plans, positive feedback. |
| Listening | Listening LCD face; subtle animated nod. | While the student speaks. |
| Thinking | Thinking face; slow neck pan to one side and back. | Processing a reply or handling a pause. |
| Confused / clarifying | Puzzled LCD face; small neck movement. | Unclear response or clarification needed. |
| Celebrating | Celebrating face; both shoulders raise and hold briefly. | Good answer or successful completion. |
| Encouraging | Gentle smile; quick two-shoulder shrug, then neutral face. | Incomplete answer or retry prompt. |
| Wave | One shoulder raises and lowers 2 or 3 times. | Greeting and goodbye. |
| Head shake | Neck pans left-right-left in small steps. | Modeling a gentle "no"; use sparingly. |
| Turn toward student | Torso pans toward student, then neck centers. | Student arrival, start of interaction. |
| Sleep / idle | Sleeping face; torso slightly away; shoulders down. | Nobody nearby or session finished. |

Shared interaction loop: Presence (IR wakes Gigi) > Greet > Prompt > Listen
(VAD) > Evaluate (speech to text, keyword/fuzzy matching) > Feedback >
Explain > Continue or close.

Design takeaway: Gigi demonstrates nonverbal behaviors but never implies it can
read the student's body language. When Gigi waves, it can explain that waving
is a friendly greeting; when it nods, that nodding shows you are listening.

---

## Implementation adjustments (agreed after the hardware feasibility review)

These change how the scenarios are written in JSON. They exist because
scripted replies can only react to answer types Gigi can recognize.

1. **Names (S1 step 2):** speech recognition often misspells names, especially
   non-Western ones (the laptop test heard "Pratham" as "Bratang"). Gigi
   never repeats the student's name: "Nice to meet you, Alex!" becomes "Nice
   to meet you!", and the closing becomes "It was nice meeting you!".
2. **"How's your day going?" (S1 step 3):** add a negative answer type
   ("tired", "bad", "stressed", "long day", "not great") with a kind reply
   ("Oh no, I hope it gets better! It's okay to be honest in small talk.").
   Never reply "That's good!" to everything.
3. **Campus activity follow-up (S1 step 5):** the student can name any
   activity, so the follow-up must be generic: "That sounds fun! How did you
   get into that?" Only add specific branches for very common answers
   (library, gym, eating, studying).
4. **Day and time (S3 steps 3A and 4):** the student may propose another day or
   time. Use `save_as: "day"` / `"time"` and repeat the student's own choice
   back ("{day} at {time}, got it!"), with `say_without_slot` versions.
5. **Decline branch (S3 3B):** after a decline, skip the "When are we
   meeting?" step and go straight to the closing.
6. **"Maybe" (S3 step 2):** treat as a soft decline: "No worries! Want to
   try another day?"
7. **Turn toward student:** the IR sensor gives distance, not direction, so
   "turn toward student" means "turn to face the front".
8. **Overlapping speech:** Gigi ignores the microphone while it talks. Keep
   Gigi's lines short (1 to 3 sentences) so students do not talk over it.
