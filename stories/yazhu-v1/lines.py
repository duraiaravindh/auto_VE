"""The user's transcript of the Yazhu podcast (English translation), in recording order. H = Durai, Y = Yazhu,
B = background voice. Private names are already replaced by [beep] (the audio is bleeped at the same words).
L[i] is (who, text); make_ep.py picks lines by index."""
L = [
    ("H", "Is it okay?"),  # 0
    ("H", "Congratulations. What bro?"),
    ("B", "Hey, it looks a bit dull... what have you put on?"),
    ("H", "The brightness on my screen is low. What is your name?"),
    ("Y", "Yaazhini."),
    ("H", "She is over there, right? Sorry, I was looking here and talking."),  # 5
    ("H", "Okay, let me just stay put here. I have no problem either. Okay, shall we?"),
    ("H", "Okay. Hi guys! So, today is my first podcast video."),
    ("H", "My little guest today is [beep] bro's daughter. We'll edit all that out."),
    ("H", "So, welcome to our podcast. So, she is Yaazhini. You have a YouTube channel, right? What is the name of your channel?"),
    ("Y", "Yaazhini Talks channel."),  # 10
    ("H", "You have to look there and speak."),
    ("Y", "Yaazhini Talks channel."),
    ("H", "Okay. So, we are going to interview Yaazhini today."),
    ("H", "We'll see what her school life is like, what her ambition is, what she does in her free time, and what her morning routine is."),
    ("H", "So, vanakkam. Say vanakkam. Okay, say hi, hi."),  # 15
    ("Y", "Hi."),
    ("H", "Hey, look here, should we talk or not?"),
    ("Y", "We should talk."),
    ("H", "Then talk happily, okay? Okay. What is your name?"),
    ("Y", "Yaazhini."),  # 20
    ("H", "Okay. So, how old are you?"),
    ("Y", "Six years."),
    ("H", "Six years. Okay. So, when is your birthday, what is your date of birth?"),
    ("H", "You don't know? Alright, okay. What is your father's name?"),
    ("Y", "[beep]"),  # 25
    ("H", "There's some disturbance, one minute. Okay. What is your father's name?"),
    ("Y", "[beep]"),
    ("H", "[beep]? Okay. Mother's name?"),
    ("Y", "[beep]"),
    ("H", "Okay. What is your favourite food?"),  # 30
    ("Y", "Idiyappam."),
    ("H", "Idiyappam? That sounds new! Idiyappam? Okay. What is your favourite colour?"),
    ("Y", "Pink, purple."),
    ("H", "Pink and purple. Okay. So, what is your school's name?"),
    ("Y", "[beep]"),  # 35
    ("H", "Okay, what class are you in?"),
    ("Y", "UKG."),
    ("H", "UKG. Okay, what are your friends' names?"),
    ("Y", "[beep]"),
    ("H", "[beep]?"),  # 40
    ("Y", "[beep]"),
    ("H", "Disturbance! Okay. Which subject do you like the most in school?"),
    ("Y", "English."),
    ("H", "English? Okay. Can you say any rhymes in English?"),
    ("Y", "Reading, like that..."),  # 45
    ("H", "What, dear?"),
    ("Y", "Reading..."),
    ("H", "Speak loudly, I can't hear."),
    ("Y", "Reading."),
    ("H", "They just have reading? Okay. What is your favourite cartoon?"),  # 50
    ("Y", "Dora."),
    ("H", "Dora? Why is Dora your favourite cartoon?"),
    ("H", "What does Dora do? You don't know? Okay, who all come in Dora? Tell me."),
    ("H", "Why aren't you talking? You're the one who said we can do an interview. Hello..."),
    ("Y", "Dora and..."),  # 55
    ("H", "Talk happily. How do you talk to your chitha? Happily, right? Talk to me the same way."),
    ("Y", "Dora and Bujji come."),
    ("H", "Who else? Dora, Bujji, who else? You missed an important one."),
    ("Y", "Map."),
    ("H", "Map, and one more? The fox! Did you forget? Okay. What other cartoon do you like?"),  # 60
    ("Y", "Peppa Pig."),
    ("H", "I didn't understand."),
    ("Y", "Peppa Pig."),
    ("H", "Oh, good, good, good. You already said idiyappam is your favourite food. What other food do you like?"),
    ("Y", "Apple."),  # 65
    ("H", "Apple. Okay. Do you like going to school? What do you do at school?"),
    ("Y", "At school, if they ask us to write one page, I write two pages."),
    ("H", "If they ask you to write one page, you write two pages? What do you write?"),
    ("Y", "Maths."),
    ("H", "Maths, okay. Do you draw? What do you draw?"),  # 70
    ("Y", "Tree."),
    ("H", "Tree, okay."),
    ("Y", "Rainbow."),
    ("H", "Rainbow, okay."),
    ("Y", "Butterfly."),  # 75
    ("H", "Butterfly, okay. What colour is a tree?"),
    ("Y", "Green colour."),
    ("H", "Green. The leaves are green, right? And the trunk below?"),
    ("Y", "Brown."),
    ("H", "Good. What colours are in a rainbow, do you know?"),  # 80
    ("Y", "Red, orange, yellow, green, light green..."),
    ("H", "Okay, knowing this much is enough. Good, good, good. Clap for yourself."),
    ("H", "Look, the audience is just sleeping. Tell them to clap."),
    ("H", "Okay, English is your favourite subject. What do you like most about your school?"),
    ("H", "Did you forget school already?"),  # 85
    ("Y", "Playing in the daycare in the evening."),
    ("H", "You like playing in the daycare? Okay. What else do you do at school?"),
    ("Y", "Eat lunch."),
    ("H", "Okay. What is your day-to-day routine? I saw your channel, you posted your routine, right?"),
    ("Y", "I posted a video of brushing my teeth."),  # 90
    ("H", "Hmm okay. Speak up, what happens if you keep playing with that? I'll only know if you tell me."),
    ("H", "Sit casually and talk happily. The camera is running over there, you have to look there, right?"),
    ("H", "The Yaazhini who talked the other day isn't talking today. Why aren't you talking today?"),
    ("Y", "I keep smiling."),
    ("H", "Look how I'm sitting. Sit happily like that. Sit normally. Did you sit?"),  # 95
    ("H", "The other day you sang Kalaivani so happily. Let's talk happily like that, okay? What is your favourite snack?"),
    ("Y", "Orange."),
    ("H", "Orange. That's a fruit, right? You already said apple. Is orange your favourite snack?"),
    ("H", "What else? Do you eat any protein? What protein do you eat?"),
    ("Y", "Egg."),  # 100
    ("H", "Egg? Okay. How does one day go for you? A whole day?"),
    ("Y", "It goes well."),
    ("H", "It goes well? Alright. What is your native place?"),
    ("Y", "[beep] and Trichy."),
    ("H", "[beep] and Trichy? Okay. Who lives in [beep]?"),  # 105
    ("Y", "Grandpa, grandma."),
    ("H", "Grandpa and grandma live there? What do they do?"),
    ("Y", "Grandpa retired from office."),
    ("H", "Okay, grandpa retired? You have to look there and speak. Say hi."),
    ("Y", "Hi."),  # 110
    ("H", "Say hi to grandpa. Say \"Hi grandpa\"."),
    ("Y", "Hi grandpa."),
    ("H", "Say \"Hi grandma\". Say hi to everyone, they'll all watch this."),
    ("Y", "Hi."),
    ("H", "Everyone will watch it, you know? So smile and say hi to everyone watching, right?"),  # 115
    ("H", "Tell me. What do you do when you go to your village?"),
    ("Y", "When I go to my village, I play in the mud."),
    ("H", "You play in the mud? Do you like Chennai or your village?"),
    ("Y", "I like my village."),
    ("H", "Why, don't you like Chennai? Why not?"),  # 120
    ("H", "Because here they make you go to school? What do you like?"),
    ("Y", "I like going to school."),
    ("H", "Then why don't you like it? Alright. Do you like your village or Trichy?"),
    ("Y", "Trichy."),
    ("H", "Trichy? What's in Trichy? Who is in Trichy?"),  # 125
    ("Y", "My akka is in Trichy."),
    ("H", "Oh, your akka is there? Do you two play together? Okay. What is your dream? Your ambition?"),
    ("H", "Tell me."),
    ("Y", "I don't know."),
    ("H", "The other day you said you want to be a doctor? Forgot? Who taught you to record videos for Instagram? You do vlogs, right? How?"),  # 130
    ("Y", "I do it myself."),
    ("H", "How? What did you watch to learn it?"),
    ("Y", "I learned it myself."),
    ("H", "You learned it yourself? We saw your reel explaining how to use ChatGPT. How do you know how to use ChatGPT?"),
    ("Y", "I learned it by watching my grandpa."),  # 135
    ("H", "Grandpa uses it? Okay. What..."),
    ("Y", "Grandma never wears a chudidhar, so grandpa asks ChatGPT to make her photo look like she's wearing one."),
    ("H", "Grandpa edits grandma's photo like that? Alright. What else does ChatGPT do, do you know?"),
    ("H", "Sit properly, Yazhu. Would you sit like this in front of grandpa? Fidgeting like this?"),
    ("H", "Tell me, what else do you know about ChatGPT? You're raising your hand, I know you know. Stay still."),  # 140
    ("H", "Tell me, dear, what else does ChatGPT do?"),
    ("Y", "If we ask it any question, it answers."),
    ("H", "It answers if we ask a question?"),
    ("Y", "And it tells lots of stories."),
    ("H", "It tells stories? Okay. Have you used ChatGPT? On whose phone?"),  # 145
    ("Y", "My dad's..."),
    ("H", "The camera won't see you, look here."),
    ("Y", "I've used it on my dad's phone and my grandpa's phone."),
    ("H", "Sit properly and look at that. Should I put that over here? Okay, done."),
    ("H", "Okay, what else have you learned? What did you learn from your dad?"),  # 150
    ("Y", "Gravity."),
    ("H", "Gravity? What did you learn from your dad?"),
    ("Y", "Gravity."),
    ("H", "Meaning? Alright, gravity. And from your mum? Okay, we'll cut this part."),
    ("H", "Who cooks at home, dad or mum?"),  # 155
    ("Y", "Aunty."),
    ("H", "Which aunty?"),
    ("Y", "She comes to cook."),
    ("H", "Oh, okay. If she isn't there, who cooks?"),
    ("Y", "Mum cooks."),  # 160
    ("H", "Okay. Does mum cook well, or dad? Wait. Of the food mum cooks, what's your favourite?"),
    ("Y", "Paneer."),
    ("H", "Paneer?"),
    ("Y", "Paneer."),
    ("H", "Don't keep touching your hair. Keep both hands here. Sit in the centre. What food that mum makes do you like most?"),  # 165
    ("Y", "Paneer."),
    ("H", "Paneer? Okay."),
    ("Y", "She puts masala and fries it for me."),
    ("H", "Oh... she says she knows a cake recipe. Really? It'd be great if you share a lot."),
    ("H", "I heard you know a cake recipe? Tell our viewers how to make a cake: step 1, step 2, step 3. Go ahead."),  # 170
    ("Y", "First..."),
    ("H", "Look there and say it."),
    ("Y", "First, put in three portions of butter, then some sugar, mix it, then add eggs, two eggs, mix it, and add vanilla..."),
    ("H", "Okay, vanilla flavour. Okay, keep your hands here."),
    ("Y", "Add it, and then..."),  # 175
    ("H", "Should we mix it?"),
    ("Y", "Mix it. There's a bowl for pouring cake, right? Put butter on it, cut a butter paper in its shape, place it inside, pour in the cake mix, and in the pan..."),
    ("H", "Put it in the pan?"),
    ("Y", "By the time it goes soft, it'll be ready."),
    ("H", "Okay, after putting it in the pan, where do you put it?"),  # 180
    ("Y", "In the oven."),
    ("H", "In the oven? Okay. Not bad! Who taught you all this?"),
    ("Y", "I watched and learned it myself."),
    ("H", "Tell me what all you watch and learn..."),
    ("Y", "I learned it by watching Steffi Ulagam."),  # 185
    ("H", "On what?"),
    ("Y", "Watching Steffi Ulagam on YouTube."),
    ("H", "Steffi Ulagam? Yes..."),
    ("Y", "On YouTube."),
    ("H", "You learned from it? Okay, what other recipes do you know?"),  # 190
    ("Y", "I know how to make pancakes."),
    ("H", "Tell the audience how to make pancakes. Go ahead, sit just like this."),
    ("Y", "For pancakes..."),
    ("H", "What is step 1?"),
    ("Y", "First, take a banana, add some oats..."),  # 195
    ("H", "Okay."),
    ("Y", "Add an egg, then sugar, mix it, and pour it like a dosa, and it's ready."),
    ("H", "The pancake is ready? Take note everyone, try it and tell us in the comments, okay?"),
    ("H", "What else have you learned on your own, from YouTube or watching things around you?"),
    ("Y", "I learned vowels."),  # 200
    ("H", "Vowels! Tell us, what are the vowels?"),
    ("Y", "A, E, I, O, U."),
    ("H", "Not bad! English really is your favourite subject. Okay, you know vowels."),
    ("H", "What is your favourite sport? We've been talking about food all this time, right? What do you play?"),
    ("Y", "Pretend play."),  # 205
    ("H", "Meaning?"),
    ("Y", "Pretend play, they do it at our school too. Like the doctor game, they do pretend play like that."),
    ("H", "Oh, pretend play! Which character do you pretend to be?"),
    ("Y", "Everyone gets a chance to be the doctor."),
    ("H", "Like a doctor, okay. Show us how a doctor does it."),  # 210
    ("H", "What does a doctor do? Okay, I'm the patient. What does the doctor ask first when the patient comes in?"),
    ("Y", "They ask, \"What happened?\""),
    ("H", "Okay, I have a fever. What does the doctor say next?"),
    ("H", "It's pretend play, you're the doctor, right? What does the doctor do first? Take the stethoscope and..."),
    ("Y", "They check."),  # 215
    ("H", "Check and say, \"Okay, nothing serious, take these tablets...\""),
    ("Y", "They say, \"You'll get better.\""),
    ("H", "And if it doesn't get better, \"Come back and see me,\" right? You didn't talk like a doctor at all! What other character do you pretend to be?"),
    ("Y", "Puppet show."),
    ("H", "Puppet show? Do you have puppet shows at your school?"),  # 220
    ("Y", "At our school, only ma'am does the puppet show for us."),
    ("H", "Okay, what characters do they act?"),
    ("Y", "Now this year... they had community helpers now."),
    ("H", "What, dear?"),
    ("Y", "Last year they had community helpers, with the tailor and the elephant story. Now there are no stories yet; now the seasons have changed."),  # 225
    ("H", "Okay, do you know the tailor and the elephant story?"),
    ("Y", "Every year at our school, they keep changing the board pictures."),
    ("H", "They keep changing it. So do you know the story? No? Okay, no problem."),
    ("H", "So what other talents do you have? We've seen you sing Kalaivani, talk about ChatGPT, about cooking..."),
    ("Y", "If I draw a snowman, I draw it so it looks like snow is falling."),  # 230
    ("H", "You draw like that? You have drawing skills? What do you like to draw?"),
    ("Y", "Carrot."),
    ("H", "Carrot. Okay, what colour is a carrot?"),
    ("Y", "Orange."),
    ("H", "Okay, orange. Do you eat carrots? Raw or as juice?"),  # 235
    ("Y", "I mix it with sambar rice and eat it."),
    ("H", "Okay. What else should I ask... do you like pets? Which pet?"),
    ("Y", "Dog."),
    ("H", "You like dogs? I like dogs too."),
    ("Y", "Here, there used to be tiny puppies..."),  # 240
    ("H", "There were lots of puppies outside, right? Yes, we saw them."),
    ("Y", "They came back again."),
    ("H", "They came back? I like dogs too. We had a dog at home, not anymore. Okay. What other pet do you like?"),
    ("Y", "I like cats."),
    ("H", "Cats? Okay. What does a cat do? Why do you like cats?"),  # 245
    ("H", "Don't touch your hair. Sit casually, happily. Ready? Shall we retake? Okay, let's ask now. What do you want to become in the future?"),
    ("Y", "I want to become the CEO of dad's office."),
    ("H", "You want to be a CEO like dad? Is your dad a CEO?"),
    ("Y", "Dad... CEO of dad's office."),
    ("H", "You want to be the CEO of dad's office? Congratulations! Becoming a CEO takes a lot of effort, right? So what do you need to do?"),  # 250
    ("Y", "Study."),
    ("H", "Study, and work really hard, okay? What has dad bought for you? Do you like dad more or mum more?"),
    ("Y", "Mum."),
    ("H", "Mum? You like mum a lot? Alright. What has dad bought for you, and what does mum do?"),
    ("Y", "Dad bought this bag..."),  # 255
    ("H", "[beep] bro, this is the bag you bought her, okay? Alright, how did your last birthday go? We were all there. How was it?"),
    ("Y", "It went well."),
    ("H", "Who came to your house?"),
    ("Y", "I still have many more birthdays to come."),
    ("H", "Yes, many more, correct. Who came on your last birthday?"),  # 260
    ("Y", "On my last birthday, I invited my friends."),
    ("H", "Hmm okay. What are your friends' names?"),
    ("Y", "But only two came; one of them came while I was still sleeping."),
    ("H", "Really, she came while you were sleeping? Did she wake you up?"),
    ("Y", "No, I woke up just before the birthday started. She came right then..."),  # 265
    ("H", "Oh, the first surprise! Okay, what's her name?"),
    ("Y", "[beep]"),
    ("H", "[beep], okay, good, good."),
    ("Y", "I invited my old friends too."),
    ("H", "Did everyone come? Super. Where is your dad's office? Right here! There are employees in your dad's office, right? Do you talk to them?"),  # 270
    ("H", "Do you know their names? A girl came from your hometown, right? Do you know her name? No?"),
    ("H", "Look here: my name is Durai. Okay, remember that. Her name is [beep]."),
    ("Y", "[beep]"),
    ("H", "Ah. What's my name?"),
    ("Y", "Durai."),  # 275
    ("H", "That brother's name is [beep]."),
    ("Y", "[beep]"),
    ("H", "The akka inside is [beep]."),
    ("Y", "[beep]"),
    ("H", "Okay? If anyone asks who's in your company, you tell them their names, okay?"),  # 280
    ("Y", "I come to check sometimes, even at night."),
    ("H", "Why, dear?"),
    ("Y", "Even at night, I come here to the office to check."),
    ("H", "Why, what do you check?"),
    ("Y", "I check and go back."),  # 285
    ("H", "You just come to take a look? There's an editor sitting there, do you know his name? [beep]."),
    ("Y", "[beep]"),
    ("H", "Okay. Remember them all. What is your favourite toy? I heard you have lots of toys in your village. Which is your favourite?"),
    ("Y", "Kitchen set."),
    ("H", "Kitchen set, okay. What do you do with it?"),  # 290
    ("Y", "We play cooking with it in the mud. There are lots of stones there, lots of stones, like building houses."),
    ("H", "Okay."),
    ("Y", "We play with those for a bit."),
    ("H", "You play with them? Alright. Can you dance? We've never seen you dance."),
    ("Y", "Watch on YouTube."),  # 295
    ("H", "You've danced on YouTube? Or you'll dance and upload it from now on? Okay. Apart from Kalaivani, what other songs do you know?"),
    ("Y", "I know two Murugan songs."),
    ("H", "Which song, tell us."),
    ("Y", "Aadi meedhi aadi vaithu, pachai mayil vaaganane..."),
    ("H", "Super! Will you sing Pachai Mayil Vaaganane? Now? Why not?"),  # 300
    ("Y", "Watch on YouTube."),
    ("H", "This is going on YouTube too! Sing it, we'll upload it. Shall we sing it at the end? I love that song too. Just two lines."),
    ("Y", "At the end."),
    ("H", "Sing it at the end, okay. What else does Yazhu like?"),
    ("Y", "I like drawing the most."),  # 305
    ("H", "You like drawing the most, okay. Would you like to say anything to the people watching?"),
    ("H", "Many people will watch this. What would you tell them? Say: eat well, stay healthy, okay? Sit straight..."),
    ("Y", "Eat well and..."),
    ("H", "Sit straight, look there and say it."),
    ("Y", "Eat well and..."),  # 310
    ("H", "Look here: \"Hi...\""),
    ("Y", "Hi."),
    ("H", "\"Everyone watching this video...\" Sit straight, dear. Okay. Now say it, \"Hi...\""),
    ("Y", "Hi."),
    ("H", "Go ahead. Give your message to the viewers."),  # 315
    ("Y", "Everyone watching this video..."),
    ("H", "Do you only talk when vlogging? Say: \"Everyone watching this video, eat well and stay healthy. See you in the next video.\""),
    ("H", "You're closing the show now. The shot only ends once you say it. Look there and say hi."),
    ("Y", "Hi, everyone watching this video, stay healthy."),
    ("H", "Say it loudly. Sit straight, like me. Ready, take."),  # 320
    ("Y", "Hi, everyone watching this video, stay healthy."),
    ("H", "Eat healthy and..."),
    ("Y", "Eat healthy and..."),
    ("H", "...stay healthy."),
    ("Y", "...stay healthy."),  # 325
    ("H", "Follow Yaazhini Talks."),
    ("Y", "Follow Yaazhini Talks."),
    ("H", "Now you say it, from the beginning. Otherwise they'll know I prompted you."),
    ("Y", "Hi, everyone watching this video, eat healthy and stay healthy."),
    ("H", "Next... follow Yaazhini Talks."),  # 330
    ("Y", "Follow Yaazhini Talks."),
    ("H", "Take care."),
    ("Y", "Take care."),
    ("H", "Bye."),
    ("Y", "Pachai mayil vaaganane..."),  # 335
    ("H", "Shall we start? We're ending with a song. Tell us how it is in the comments. Start."),
    ("S", "O Lord who rides the green peacock,\nCome, Subramaniya, young son of Shiva,"),
    ("S", "All my love I have placed on you, my Lord,"),
    ("S", "Even if my words are childlike,\nI will sing to you with love,"),
    ("S", "Please forget all my troubles..."),  # 340
    ("H", "Look there and sing happily with a smile."),
    ("S", "Stay with me as my very own,"),
    ("S", "On the shore of the wavy sea,\nO our beloved Shanmuga,"),
    ("S", "If you grant me a steady life,\ncountless salutations to you."),
    ("S", "On the shore of the wavy sea,\nO our beloved Shanmuga,"),  # 345
    ("S", "If you grant me a steady life,\ncountless salutations to you."),
    ("H", "Pachai mayil vaa... finish it."),
    ("Y", "I finished."),
    ("H", "Okay. Say, \"If you liked this song...\""),
    ("Y", "If you liked this song, like it."),  # 350
    ("H", "Look there and say it, it'll look good."),
    ("Y", "If you liked this song, like..."),
    ("H", "There, there. I'll turn away, okay? You say it, I'll turn around."),
    ("Y", "If you liked this song, like it..."),
    ("H", "Share it."),  # 355
    ("Y", "Share it."),
    ("H", "Subscribe."),
    ("Y", "Subscribe."),
    ("H", "Do it like me: \"See you next video.\""),
    ("Y", "See you next video."),  # 360
    ("H", "Bye."),
    ("Y", "Bye."),
    ("H", "Done! Okay, now we need to edit this..."),
    ("Y", "I'm going upstairs."),
    ("H", "Alright, go ahead. When do you need this?"),  # 365
]

if __name__ == "__main__":
    with open("stories/yazhu-v1/work/lines.txt", "w", encoding="utf-8") as f:
        for i, (w, t) in enumerate(L):
            f.write(f"{i:3d} {w}: {t}\n")
    print(len(L), "lines")
