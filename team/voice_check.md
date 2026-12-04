# Voice check sheet (owner: Ishika)

Fill this in on the robot during the group session (Saturday and Sunday).
Gigi speaks each line; listen, then write `yes` or `no` in the fourth column.
If it sounds wrong, write the spelling that fixes it in the `Fix` column
(for example `Gee-gee`). Then add it to `PRONUNCIATION_FIXES` in
`src/gigi/activities/social_practice/common/sp_voice.py`.

How the lines were made: every `say`, `explain` and `say_without_slot` text in
the three scenario files, copied exactly. A `{day}`, `{time}` or `{place}` in a
line is filled in with what the student said; the note in brackets tells you
what to say to test it. "no slot" lines are used when Gigi could not pick out
the detail.

Fixes already in place: `Gigi` is said "Gee-gee", `PM` is said "P M" and
`What's up` is said "Whats up". Do not write these in the Fix column again
unless they still sound wrong.

## Part 1: the 10 most important lines (test these first)

Greetings, the name, times. These cover every unusual word on the list.

| Scenario | Step | Line | Sounds right? (yes/no) | Fix |
|---|---|---|---|---|
| S1 | greet | Hi! I'm Gigi. I don't think we've met before. What's your name? |  |  |
| S1 | greet (fallback) | That's okay! You can say something like: Hi, I'm Alex. Nice to meet you! |  |  |
| S1 | whats_up | When a classmate says 'What's up?', what would you say? |  |  |
| S1 | whats_up (short_casual) explain | 'What's up' is just a casual hello. No need to explain your whole day. |  |  |
| S2 | thanking (no_thanks_word) | You're welcome! Tip: adding 'thank you' is always a nice touch. |  |  |
| S3 | ask_time | How about 2 PM? |  |  |
| S3 | ask_time (other_time) | {time} works! Let's meet at the campus coffee shop. (test: student says "3:30 PM") |  |  |
| S3 | ask_time (other_time) | {time} works! Let's meet at the campus coffee shop. (test: student says "4 o'clock") |  |  |
| S3 | confirm_plan (has_time) | Exactly! {day} at {time} at the campus coffee shop. (test: student says "Saturday at 2 PM") |  |  |
| S3 | suggest (accept) explain | 'That sounds fun' or 'I'd love to' are natural ways to accept an invitation. |  |  |

## Part 2: every line Gigi says


### Scenario 1: Meeting and talking to someone new

| Scenario | Step | Line | Sounds right? (yes/no) | Fix |
|---|---|---|---|---|
| S1 | greet | Hi! I'm Gigi. I don't think we've met before. What's your name? |  |  |
| S1 | greet (full_intro) | Nice to meet you too! That's a friendly way to introduce yourself. |  |  |
| S1 | greet (full_intro) explain | It shows you're happy to meet them. |  |  |
| S1 | greet (name_only) | That's a good start. Next time, add: Nice to meet you too! |  |  |
| S1 | greet (fallback) | That's okay! You can say something like: Hi, I'm Alex. Nice to meet you! |  |  |
| S1 | greet (silence) | No rush! You can just tell me your name. |  |  |
| S1 | greet (after_max_retries) | Here's one way to say it: Hi, I'm Alex. Nice to meet you! Let's keep going. |  |  |
| S1 | small_talk | So, how's your day going? |  |  |
| S1 | small_talk (positive_ask_back) | I'm glad! My day is going well too, thanks for asking. |  |  |
| S1 | small_talk (positive_ask_back) explain | Asking a question back, like 'How about you?', keeps a casual conversation going. |  |  |
| S1 | small_talk (negative) | Oh no, I hope it gets better! It's okay to be honest in small talk. |  |  |
| S1 | small_talk (positive) | That's good! I've had a nice day too. |  |  |
| S1 | small_talk (positive) explain | Asking 'How about you?' back is a great way to keep a casual conversation going. |  |  |
| S1 | small_talk (fallback) | That's okay! A short answer works, like 'Pretty good, how about you?' |  |  |
| S1 | small_talk (silence) | No rush! A short answer like 'Pretty good!' is perfect. |  |  |
| S1 | small_talk (after_max_retries) | Here's one way to answer: Pretty good, how about you? Let's keep going. |  |  |
| S1 | whats_up | When a classmate says 'What's up?', what would you say? |  |  |
| S1 | whats_up (short_casual) | Nice! That's a perfect casual answer. |  |  |
| S1 | whats_up (short_casual) explain | 'What's up' is just a casual hello. No need to explain your whole day. |  |  |
| S1 | whats_up (long_answer) | Good try! A short answer is enough here. For example: Not much, you? |  |  |
| S1 | whats_up (long_answer) explain | 'What's up' is just a casual hello, not a real question. |  |  |
| S1 | whats_up (fallback) | That's okay! Keep it short, like 'Not much, you?' or 'Just heading to class!' |  |  |
| S1 | whats_up (silence) | No rush! A short answer like 'Not much!' is all you need. |  |  |
| S1 | whats_up (after_max_retries) | A short answer works best, like: Not much, how about you? Let's keep going. |  |  |
| S1 | pause_intro | Little pauses in a conversation are totally normal! A simple question can keep things going. |  |  |
| S1 | campus_question | What do you like doing around campus? |  |  |
| S1 | campus_question (library_study) | That's nice! A quiet place to study is great to have on campus. |  |  |
| S1 | campus_question (library_study) explain | Sharing what you like doing gives the other person something easy to ask about. |  |  |
| S1 | campus_question (gym_sports) | That's awesome! Staying active is a great way to meet people too. |  |  |
| S1 | campus_question (gym_sports) explain | Sharing what you like doing gives the other person something easy to ask about. |  |  |
| S1 | campus_question (food_coffee) | That sounds great! Trying food spots on campus is always fun. |  |  |
| S1 | campus_question (food_coffee) explain | Sharing what you like doing gives the other person something easy to ask about. |  |  |
| S1 | campus_question (dont_know) | That's okay! You can just say: I'm still exploring campus. |  |  |
| S1 | campus_question (dont_know) explain | Saying you're new is a great conversation starter. People often suggest fun things to try. |  |  |
| S1 | campus_question (any_activity) | That sounds fun! |  |  |
| S1 | campus_question (any_activity) explain | Sharing what you like doing gives the other person something easy to ask about. |  |  |
| S1 | campus_question (fallback) | That's okay! Try a full sentence, like 'I like going to the gym.' |  |  |
| S1 | campus_question (silence) | No rush! You can say something simple, like 'I like going to the library.' |  |  |
| S1 | campus_question (after_max_retries) | Here's one way to answer: I like studying at the library. Let's keep going. |  |  |
| S1 | closing | It was nice meeting you! I'll see you around. |  |  |
| S1 | closing (friendly_goodbye) | Bye! It was great talking with you. |  |  |
| S1 | closing (friendly_goodbye) explain | 'Nice meeting you' and 'See you around' are friendly ways to end a chat. |  |  |
| S1 | closing (fallback) | That's okay! You can say 'Nice meeting you too! Bye!' |  |  |
| S1 | closing (silence) | No rush! You can just say 'Bye, see you around!' |  |  |
| S1 | closing (after_max_retries) | Here's one way to say goodbye: Nice meeting you too, see you around! |  |  |

### Scenario 2: Asking for help

| Scenario | Step | Line | Sounds right? (yes/no) | Fix |
|---|---|---|---|---|
| S2 | set_scene | Let's pretend you're on campus, looking for the library. I'll be someone nearby! |  |  |
| S2 | ask_help | Hi there! Can I help you with something? |  |  |
| S2 | ask_help (polite_request) | Of course! Walk straight ahead and turn left at the student center. The library will be on your right. |  |  |
| S2 | ask_help (polite_request) explain | Nice and polite! Starting with 'Excuse me' is a good way to ask. |  |  |
| S2 | ask_help (direct_question) | Of course! Walk straight ahead and turn left at the student center. The library will be on your right. |  |  |
| S2 | ask_help (direct_question) explain | That works! A more polite way is: Could you tell me where it is? |  |  |
| S2 | ask_help (fallback) | That's okay! You can ask: Excuse me, could you tell me where the library is? |  |  |
| S2 | ask_help (silence) | Take your time. You can start by saying 'Excuse me!' |  |  |
| S2 | ask_help (after_max_retries) | That's okay! You could ask: Excuse me, where's the library? It's straight ahead, then left at the student center. |  |  |
| S2 | check_clear | Does that make sense? |  |  |
| S2 | check_clear (asks_repeat) | Good idea to ask! |  |  |
| S2 | check_clear (dont_understand) | That's okay! Next time, you can say: Could you repeat that, please? |  |  |
| S2 | check_clear (understood) | Great! Let's make sure you've got it. |  |  |
| S2 | check_clear (fallback) | That's okay! You can say 'Yes, got it!' or 'Could you repeat that, please?' |  |  |
| S2 | check_clear (silence) | Take your time. If you're not sure, you can say 'Could you repeat that?' |  |  |
| S2 | check_clear (after_max_retries) | No problem, here it is again: walk straight ahead and turn left at the student center. |  |  |
| S2 | repeat_directions | Here it is again: walk straight ahead, then turn left at the student center. |  |  |
| S2 | repeat_directions explain | It's always okay to ask someone to repeat instead of pretending to understand. |  |  |
| S2 | check_understanding | So, which way do you turn at the student center? |  |  |
| S2 | check_understanding (correct_left) | Exactly! You've got it. |  |  |
| S2 | check_understanding (correct_left) explain | Saying the key step back is a smart way to check you understood. |  |  |
| S2 | check_understanding (wrong_direction) | Close! It's left at the student center. |  |  |
| S2 | check_understanding (fallback) | That's okay! Just one word is enough: left or right? |  |  |
| S2 | check_understanding (silence) | Take your time. Just say left or right. |  |  |
| S2 | check_understanding (after_max_retries) | No problem! You turn left at the student center, and the library is on your right. |  |  |
| S2 | thanking | Is there anything else I can help with? |  |  |
| S2 | thanking (says_thanks) | You're welcome! Happy to help. |  |  |
| S2 | thanking (says_thanks) explain | Saying 'thank you' shows you appreciate someone's help. |  |  |
| S2 | thanking (no_thanks_word) | You're welcome! Tip: adding 'thank you' is always a nice touch. |  |  |
| S2 | thanking (fallback) | That's okay! You can say 'No, that's all. Thank you!' |  |  |
| S2 | thanking (silence) | Take your time. You can say 'That's all, thank you!' |  |  |
| S2 | thanking (after_max_retries) | Here's one way to say it: No, that's all. Thank you for your help! |  |  |
| S2 | closing | Good luck finding the library! Have a great day. |  |  |
| S2 | closing (you_too) | Bye! It was nice helping you. |  |  |
| S2 | closing (you_too) explain | Saying 'You too!' is a friendly way to end a conversation. |  |  |
| S2 | closing (fallback) | That's okay! You can say 'Thanks, you too!' |  |  |
| S2 | closing (silence) | No rush! You can just say 'Thanks, you too!' |  |  |
| S2 | closing (after_max_retries) | Here's one way to say goodbye: Thanks, you too! Bye! |  |  |

### Scenario 3: Making plans

| Scenario | Step | Line | Sounds right? (yes/no) | Fix |
|---|---|---|---|---|
| S3 | week_check | Let's pretend we're classmates making weekend plans. Hey! How's your week going? |  |  |
| S3 | week_check (positive_ask_back) | Going well, thanks for asking! I was thinking about doing something fun this weekend. |  |  |
| S3 | week_check (negative) | Oh no, I hope it gets better! I was thinking about doing something fun this weekend. |  |  |
| S3 | week_check (positive) | Glad to hear it! I was thinking about doing something fun this weekend. |  |  |
| S3 | week_check (fallback) | That's okay! You can say something like 'Pretty good! How about yours?' |  |  |
| S3 | week_check (silence) | No rush! A short answer like 'Pretty good!' works. |  |  |
| S3 | week_check (after_max_retries) | Here's one way to answer: Pretty good, how about yours? I was thinking about doing something fun this weekend. |  |  |
| S3 | suggest | Would you like to grab coffee sometime? |  |  |
| S3 | suggest (maybe) | No worries! Saying 'maybe' is totally fine. |  |  |
| S3 | suggest (decline) | No problem! It's okay to say no. |  |  |
| S3 | suggest (decline) explain | A polite way to say no is: Sorry, I can't this weekend. |  |  |
| S3 | suggest (accept) | Awesome! Let's figure out when. |  |  |
| S3 | suggest (accept) explain | 'That sounds fun' or 'I'd love to' are natural ways to accept an invitation. |  |  |
| S3 | suggest (fallback) | That's okay! You can say 'Sure, that sounds fun!' or 'Sorry, I can't this weekend.' |  |  |
| S3 | suggest (silence) | Take your time. You can say yes, no, or maybe! |  |  |
| S3 | suggest (after_max_retries) | Here's one way to answer: Sure, that sounds fun! Let's figure out when. |  |  |
| S3 | ask_day | Great! Are you free on Saturday? |  |  |
| S3 | ask_day (yes_free) | Awesome, Saturday it is! |  |  |
| S3 | ask_day (other_day) | {day} works for me! (test with a day or time the student says) |  |  |
| S3 | ask_day (other_day) no slot | That works for me! |  |  |
| S3 | ask_day (not_free) | No problem, what day works for you? |  |  |
| S3 | ask_day (fallback) | That's okay! You could say: Yes, I'm free! Or: How about Sunday? |  |  |
| S3 | ask_day (silence) | Take your time. You can say 'Yes, I'm free!' |  |  |
| S3 | ask_day (after_max_retries) | No problem! Let's say Saturday, then. |  |  |
| S3 | ask_time | How about 2 PM? |  |  |
| S3 | ask_time (other_time) | {time} works! Let's meet at the campus coffee shop. (test with a day or time the student says) |  |  |
| S3 | ask_time (other_time) no slot | That time works! Let's meet at the campus coffee shop. |  |  |
| S3 | ask_time (accept_time) | Perfect! Let's meet at the campus coffee shop. |  |  |
| S3 | ask_time (accept_time) explain | 'That works for me' is a natural way to agree to a time. |  |  |
| S3 | ask_time (fallback) | That's okay! You could say: That works for me! Or pick a time, like 3 PM. |  |  |
| S3 | ask_time (silence) | Take your time. You can say 'That works for me!' |  |  |
| S3 | ask_time (after_max_retries) | No problem! Let's say 2 PM at the campus coffee shop. |  |  |
| S3 | confirm_plan | So, when are we meeting? |  |  |
| S3 | confirm_plan (has_time) | Exactly! {day} at {time} at the campus coffee shop. (test with a day or time the student says) |  |  |
| S3 | confirm_plan (has_time) explain | Repeating the time and place helps make sure everyone understands the plan. |  |  |
| S3 | confirm_plan (has_time) no slot | Exactly! That's our plan. See you at the campus coffee shop! |  |  |
| S3 | confirm_plan (day_only) | Almost! Don't forget the time too. |  |  |
| S3 | confirm_plan (fallback) | That's okay! Try saying the day and the time, like 'Saturday at 2 PM.' |  |  |
| S3 | confirm_plan (silence) | Take your time. You can say the day and the time. |  |  |
| S3 | confirm_plan (after_max_retries) | No problem! Saying the day and time back helps confirm the plan. |  |  |
| S3 | closing | Looking forward to it! See you later! |  |  |
| S3 | closing (goodbye) | Bye! Have a great day! |  |  |
| S3 | closing (goodbye) explain | A friendly 'See you!' is a natural way to end a conversation. |  |  |
| S3 | closing (fallback) | That's okay! You can say 'See you then!' |  |  |
| S3 | closing (silence) | No rush! You can just say 'See you!' |  |  |
| S3 | closing (after_max_retries) | Here's one way to say goodbye: Sounds good, see you then! Bye! |  |  |
| S3 | another_day | Want to try another day? |  |  |
| S3 | another_day (agrees_later) | Sounds good! Suggesting another day keeps plans friendly. |  |  |
| S3 | another_day (not_now) | No problem! |  |  |
| S3 | another_day (fallback) | That's okay! You could say: Sure, maybe next week! Or: No thanks. |  |  |
| S3 | another_day (silence) | Take your time. You can just say yes or no. |  |  |
| S3 | another_day (after_max_retries) | That's okay! Saying 'maybe next week' is a friendly way to keep plans open. |  |  |
| S3 | closing_soft | Maybe next time, then! See you later! |  |  |
