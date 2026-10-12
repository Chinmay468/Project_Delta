"""
Builds the Complete Content Backlog for Sitcom Vault Daily Carousels
=====================================================================
Generates 20 rich, engaging, original text-only carousel concepts
for @sitcomvaultdaily (The Big Bang Theory & How I Met Your Mother).

Outputs:
- data/carousel_backlog.json (Machine-readable full slide definitions)
- data/carousel_backlog.csv (Spreadsheet-friendly overview)
"""

import json
import csv
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
JSON_PATH = DATA_DIR / "carousel_backlog.json"
CSV_PATH = DATA_DIR / "carousel_backlog.csv"

CAROUSELS = [
    {
        "id": "cr_01_sheldon_catchphrases",
        "title": "Ranking Every Sheldon Cooper Catchphrase",
        "theme": "tbbt_sheldon",
        "show": "The Big Bang Theory",
        "category": "Ranking",
        "status": "approved_for_publishing",
        "caption": "Ranking every Sheldon Cooper catchphrase from mildly irritating to television history. Did Bazinga deserve the #1 crown, or is 'That's my spot' the true undefeated king? Drop your vote below 👇\n\n#bigbangtheory #sheldoncooper #tbbt #sitcom #tbbtclips",
        "first_comment": "Hot take: 'I'm not crazy, my mother had me tested' has aged way better than Bazinga. What's your #1?",
        "slides": [
            {
                "type": "cover",
                "tag": "THE BIG BANG THEORY",
                "eyebrow": "DEFINITIVE RANKING",
                "title": "Ranking Every Sheldon Cooper Catchphrase",
                "subtitle": "From mildly irritating to iconic television history. Where does your favorite line land?",
                "preview_quote": "Number 1 changed sitcom pop culture forever."
            },
            {
                "type": "ranking",
                "badge": "#05 — THE RUNNER UP",
                "headline": "\"I'm not crazy, my mother had me tested.\"",
                "quote": "\"My mother had me tested at a very young age. The results were completely conclusive.\"",
                "body": "The ultimate defense mechanism whenever anyone questioned his peculiar social protocols. What made it legendary was Mary Cooper actually backing up the claim in Texas.",
                "takeaway": "ICONIC RATING: 8.4 / 10",
                "debate_prompt": "Did this line explain everything about Sheldon?"
            },
            {
                "type": "ranking",
                "badge": "#04 — THE LULLABY",
                "headline": "\"Soft Kitty, Warm Kitty...\"",
                "quote": "\"Soft kitty, warm kitty, little ball of fur. Happy kitty, sleepy kitty, purr purr purr.\"",
                "body": "The only medicine known to science capable of soothing a sick, delirious Sheldon. Watching Penny, Leonard, and Amy all get forced into singing it is pure comedy gold.",
                "takeaway": "ICONIC RATING: 8.9 / 10",
                "debate_prompt": "Who sang it better: Penny or Amy?"
            },
            {
                "type": "ranking",
                "badge": "#03 — THE OBSESSION",
                "headline": "\"Penny. [Knock x3] Penny. [Knock x3] Penny.\"",
                "quote": "\"I have to complete the pattern. Two knocks is unbearable to contemplate.\"",
                "body": "Started in season 2 and instantly became the most recognizable physical gag in TV history. When Sheldon explained why he does it in season 10, it turned from hilarious to heartbreaking.",
                "takeaway": "ICONIC RATING: 9.3 / 10",
                "debate_prompt": "Did you know the backstory behind the 3 knocks?"
            },
            {
                "type": "ranking",
                "badge": "#02 — THE SACRED GROUND",
                "headline": "\"That's my spot.\"",
                "quote": "\"In the winter that seat is close enough to the radiator to remain warm, yet not so close as to cause perspiration.\"",
                "body": "A masterclass in deadpan delivery. Sheldon mathematically mapped the airflow, television angle, and conversational acoustics of a single sofa cushion. Nobody else ever sat there in peace.",
                "takeaway": "ICONIC RATING: 9.7 / 10",
                "debate_prompt": "Would you give up your couch spot for Sheldon?"
            },
            {
                "type": "ranking",
                "badge": "#01 — THE KING",
                "headline": "\"Bazinga!\"",
                "quote": "\"You have fallen victim to one of my classic practical jokes! Bazinga!\"",
                "body": "First uttered in the season 2 finale, it quickly became a global phenomenon. From the ball pit escape ('Bazinga... Bazinga!') to mocking Kripke, it defined an entire era of comedy.",
                "takeaway": "ICONIC RATING: 10 / 10",
                "debate_prompt": "Is Bazinga the greatest sitcom catchphrase of all time?"
            },
            {
                "type": "cta",
                "tag": "YOUR TURN",
                "headline": "Which catchphrase do you quote the most in real life?",
                "debate_question": "Did 'Bazinga!' deserve the #1 spot, or is 'That's my spot' superior? Tell us below!",
                "comment_cta": "Drop your favorite Sheldon quote in the comments",
                "save_cta": "Save this post for your next TBBT marathon rewatch",
                "share_cta": "Share with a friend who can quote every episode",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_02_bro_code_rules",
        "title": "The 5 Most Unhinged Bro Code Rules Ranked",
        "theme": "himym_yellow",
        "show": "How I Met Your Mother",
        "category": "The Bro Code",
        "status": "approved_for_publishing",
        "caption": "Barney Stinson wrote an entire constitution for friendship, and half of it was completely unhinged. Is Article 1 the sacred truth, or did Barney break his own rules? Let us settle this 👇\n\n#himym #howimetyourmother #barneystinson #tedmosby #legendary",
        "first_comment": "Barney broke Article 1 with Robin and still expected high fives. Did the Bro Code survive? Drop your take!",
        "slides": [
            {
                "type": "cover",
                "tag": "HOW I MET YOUR MOTHER",
                "eyebrow": "BARNEY'S CONSTITUTION",
                "title": "The 5 Most Unhinged Bro Code Rules Ranked",
                "subtitle": "Barney Stinson swore an oath to these articles. Number 1 was broken on national television.",
                "preview_quote": "A living document of questionable life decisions."
            },
            {
                "type": "ranking",
                "badge": "ARTICLE 89 — SACRED BOUNDARIES",
                "headline": "\"A Mom of a Bro is forever off-limits.\"",
                "quote": "\"A Bro shall not make a move on a Bro's mother. Even if she is, in fact, a total smoke show.\"",
                "body": "One of the few rules Ted, Marshall, and Barney agreed on in principle—until Barney met Ted's mom Virginia at brunch and spent 3 episodes testing Ted's sanity.",
                "takeaway": "RESPECT SCORE: 9.0 / 10",
                "debate_prompt": "Did Barney cross the line with Virginia Mosby?"
            },
            {
                "type": "ranking",
                "badge": "ARTICLE 87 — THE MANDATE",
                "headline": "\"A Bro shall at all times say 'Yes' to 'Suit Up!'\"",
                "quote": "\"Suits are full of joy. They are the sartorial equivalent of a baby's smile.\"",
                "body": "Barney literally slept in silk suit pajamas and had a tailor on 24-hour emergency retainer. To Barney, casual wear was an act of emotional betrayal.",
                "takeaway": "ELEGANCE SCORE: 9.4 / 10",
                "debate_prompt": "Could you wear a suit every single day of your life?"
            },
            {
                "type": "ranking",
                "badge": "ARTICLE 29 — THE SISTER CLAUSE",
                "headline": "\"A Bro's sister is completely forbidden... unless granted permission in writing.\"",
                "quote": "\"Written permission must be signed in pen, notarized, and witnessed by at least one other Bro.\"",
                "body": "When Barney found out Ted had a sister (Heather), he spent 48 hours plotting ways around the clause, proving Barney's legal gymnastics rivaled high court judges.",
                "takeaway": "UNHINGED SCORE: 8.8 / 10",
                "debate_prompt": "Would you ever let your best friend date your sibling?"
            },
            {
                "type": "ranking",
                "badge": "ARTICLE 4 — THE GHOST PROTOCOL",
                "headline": "\"A Bro never admits the existence of The Bro Code to a woman.\"",
                "quote": "\"If questioned by a female, a Bro shall feign complete ignorance of any formal code.\"",
                "body": "The first rule of Bro Code is that you don't talk about Bro Code. Naturally, Ted recited entire passages to Robin within the first season.",
                "takeaway": "SECRECY SCORE: 7.9 / 10",
                "debate_prompt": "Why was Ted always the one breaking secrecy?"
            },
            {
                "type": "ranking",
                "badge": "ARTICLE 1 — THE FOUNDATION",
                "headline": "\"Bros Before Hoes.\"",
                "quote": "\"A Bro shall always place the loyalty of his fellow Bro above any temporary romantic intrigue.\"",
                "body": "The pillar of Barney's entire philosophy. Yet the biggest heartbreak of the entire series happened when Barney fell for Robin and had to face Ted across the bar.",
                "takeaway": "IMPACT SCORE: 10 / 10",
                "debate_prompt": "Did Barney betray Ted when he proposed to Robin?"
            },
            {
                "type": "cta",
                "tag": "VERDICT TIME",
                "headline": "Which Bro Code rule is the most ridiculous?",
                "debate_question": "Was Barney a loyal friend or the most manipulative wingman in television history? Tell us below!",
                "comment_cta": "Drop your favorite Barney rule or quote below",
                "save_cta": "Save this post for your next HIMYM rewatch",
                "share_cta": "Send this to your #1 wingman right now",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_03_which_character_quiz",
        "title": "Which Sitcom Vault Character Are You? (Quiz)",
        "theme": "midnight_purple",
        "show": "Sitcom Vault",
        "category": "Quiz",
        "status": "approved_for_publishing",
        "caption": "Answer these 4 quick situational questions to find out whether your soul matches Sheldon, Ted, Barney, or Penny. Comment your result below 👇\n\n#sitcomquiz #bigbangtheory #himym #sheldoncooper #tedmosby",
        "first_comment": "I took this and got 100% Penny with a splash of Sheldon. Drop your letters below!",
        "slides": [
            {
                "type": "cover",
                "tag": "SITCOM PERSONALITY QUIZ",
                "eyebrow": "4 QUICK QUESTIONS",
                "title": "Which Sitcom Vault Character Are You?",
                "subtitle": "Keep track of your letters (A, B, C, or D). Your result awaits on the final slide!",
                "preview_quote": "Are you a theoretical physicist, a hopeless romantic, or a legendary wingman?"
            },
            {
                "type": "quiz",
                "badge": "QUESTION 01 OF 04",
                "headline": "Your Friday night plans get cancelled last-minute. Your immediate reaction?",
                "body": "A) Perfect. I can organize my comic collection by chronological multiverse canon.\n\nB) Call your best friend and overanalyze the cosmic meaning of cancellation for 2 hours.\n\nC) Suit up and head to the nearest rooftop bar to make tonight legendary.\n\nD) Pop open a bottle of wine, order takeout, and fall asleep on the couch by 9 PM.",
                "takeaway": "Pick your letter: A, B, C, or D"
            },
            {
                "type": "quiz",
                "badge": "QUESTION 02 OF 04",
                "headline": "Someone sits in your favorite chair at a crowded gathering. You:",
                "body": "A) Recite the acoustic and thermal advantages of that exact coordinate until they flee.\n\nB) Sit on an uncomfortable stool and silently build resentment for 4 years.\n\nC) Challenge them to an elaborate, high-stakes game of Laser Tag or darts.\n\nD) Give them a direct look, grab your drink, and make them feel awkward until they move.",
                "takeaway": "Pick your letter: A, B, C, or D"
            },
            {
                "type": "quiz",
                "badge": "QUESTION 03 OF 04",
                "headline": "What is your philosophy on modern romance?",
                "body": "A) A comprehensive Relationship Agreement with scheduled emotional check-ins.\n\nB) You fall completely in love within 3 seconds of making eye contact.\n\nC) A 200-page playbook containing ridiculous personas and zero emotional vulnerability.\n\nD) Keep up a sarcastic emotional wall until year 4 of friendship.",
                "takeaway": "Pick your letter: A, B, C, or D"
            },
            {
                "type": "quiz",
                "badge": "QUESTION 04 OF 04",
                "headline": "What would be your greatest proudest life achievement?",
                "body": "A) Winning a Nobel Prize in Physics and having Stephen Hawking read your paper.\n\nB) Designing a skyscraper in the Manhattan skyline and finding the yellow umbrella.\n\nC) Never taking a bad photograph in your entire adult life.\n\nD) Surviving living across the hall from geniuses without losing your common sense.",
                "takeaway": "Pick your letter: A, B, C, or D"
            },
            {
                "type": "content",
                "badge": "THE RESULTS KEY",
                "headline": "Tally your answers! Who did you match?",
                "body": "• MOSTLY A's = SHELDON COOPER\nBrilliant, rigid, unapologetically particular, and secretly deeply loyal.\n\n• MOSTLY B's = TED MOSBY\nHopeless romantic, overthinker, architectural dreamer, and loyal to a fault.\n\n• MOSTLY C's = BARNEY STINSON\nHigh energy, ambitious, dramatic flair, always chasing the next legendary night.\n\n• MOSTLY D's = PENNY\nStreet-smart, grounded, emotional anchor of the group, and zero tolerance for nonsense.",
                "takeaway": "Swipe to join the debate ➔"
            },
            {
                "type": "cta",
                "tag": "SHARE YOUR RESULT",
                "headline": "Which character did you get?",
                "debate_question": "Drop your result (Sheldon, Ted, Barney, or Penny) in the comments below! Did the quiz get it right?",
                "comment_cta": "Comment your character match below 👇",
                "save_cta": "Save this quiz to send to your group chat",
                "share_cta": "Share this with a friend to test them",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_04_sheldon_actually_right",
        "title": "5 Times Sheldon Was 100% Right (And Nobody Listened)",
        "theme": "emerald_trivia",
        "show": "The Big Bang Theory",
        "category": "Trivia & Debate",
        "status": "approved_for_publishing",
        "caption": "Sheldon was insufferable, but in these 5 moments he was 100% mathematically and practically correct. Did the group owe him an apology? Tell us your take below 👇\n\n#tbbt #sheldoncooper #thebigbangtheory #sitcomfacts #leonardhofstadter",
        "first_comment": "The elevator incident alone should have earned Sheldon free rent for life. Agree or disagree?",
        "slides": [
            {
                "type": "cover",
                "tag": "THE BIG BANG THEORY",
                "eyebrow": "JUSTICE FOR SHELDON",
                "title": "5 Times Sheldon Was 100% Right (And Nobody Listened)",
                "subtitle": "Everyone called him annoying, paranoid, and stubborn. Then reality proved him right.",
                "preview_quote": "Number 1 literally saved the entire group's lives."
            },
            {
                "type": "ranking",
                "badge": "#01 — THE ELEVATOR DISASTER",
                "headline": "He literally saved everyone's lives from rocket fuel.",
                "quote": "\"You adjusted the formula incorrectly. That canister is going to detonate in under 30 seconds.\"",
                "body": "When Leonard mixed rocket fuel incorrectly in Apartment 4A, Sheldon kept his composure, dragged the smoking canister into the elevator shaft, sent it down, and pushed Leonard out of the blast zone. The broken elevator was the group's fault—not his.",
                "takeaway": "HERO STATUS: 10 / 10",
                "debate_prompt": "Why did Leonard never thank him properly for this?"
            },
            {
                "type": "ranking",
                "badge": "#02 — HOWARD'S SPACE TOILET",
                "headline": "He warned Howard about the zero-gravity waste disposal.",
                "quote": "\"The zero-g pressure differential will cause a catastrophic backflow of organic material.\"",
                "body": "Howard mocked Sheldon for being purely theoretical without hands-on engineering skills. 48 hours later, Howard's toilet on the ISS malfunctioned exactly as Sheldon calculated, requiring a space-walk repair.",
                "takeaway": "ACCURACY: 100%",
                "debate_prompt": "Was Sheldon right about physics vs engineering?"
            },
            {
                "type": "ranking",
                "badge": "#03 — THE BITCOIN FLASH DRIVE",
                "headline": "He predicted crypto's explosion and protected Leonard's investment.",
                "quote": "\"I transferred your mined cryptocurrency onto the keychain drive you carry everywhere.\"",
                "body": "When Bitcoin was worth pennies, Leonard, Howard, and Raj mined coins and cut Sheldon out. Seven years later, when the coins were worth hundreds of thousands, Sheldon revealed he had secured them on Leonard's lost laptop.",
                "takeaway": "FORESIGHT: 9.8 / 10",
                "debate_prompt": "Did the guys deserve to lose the Bitcoin?"
            },
            {
                "type": "ranking",
                "badge": "#04 — PENNY'S REVENUE POTENTIAL",
                "headline": "He told Penny she was built for sales, not acting.",
                "quote": "\"You possess high emotional intelligence and an uncanny ability to disarm hostile conversationalists.\"",
                "body": "While Leonard patronized Penny's failed acting auditions, Sheldon bluntly told her that her real talent was persuasion. When Penny joined Bernadette's pharmaceutical sales team, she made triple Leonard's salary within a year.",
                "takeaway": "CAREER ADVICE: 9.5 / 10",
                "debate_prompt": "Was Penny happier in sales than acting?"
            },
            {
                "type": "ranking",
                "badge": "#05 — SUPER-ASYMMETRY",
                "headline": "He stuck to his intuition when Russian physicists attacked his paper.",
                "quote": "\"The mathematical beauty of the theory is too elegant to be discarded by incomplete observational data.\"",
                "body": "When rival physicists Pemberton and Campbell tried to steal credit and disprove the paper, Sheldon held the line on Amy's original equations. That stubbornness won them the Nobel Prize in Physics.",
                "takeaway": "NOBEL LEVEL: UNDEFEATED",
                "debate_prompt": "Could Sheldon have won the Nobel without Amy?"
            },
            {
                "type": "cta",
                "tag": "THE VERDICT",
                "headline": "Did the group treat Sheldon too harshly?",
                "debate_question": "Was Sheldon a misunderstood genius or an unbearable roommate who just happened to be right? Tell us below!",
                "comment_cta": "Drop your favorite Sheldon vindication moment",
                "save_cta": "Save this post for your next rewatch debate",
                "share_cta": "Share with someone who hates Sheldon Cooper",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_05_slap_bet_ranked",
        "title": "All Slaps in the HIMYM Slap Bet Ranked by Damage",
        "theme": "crimson_debate",
        "show": "How I Met Your Mother",
        "category": "Ranking",
        "status": "backlog",
        "caption": "The Slap Bet lasted 8 seasons and inflicted permanent psychological damage on Barney Stinson. Which of Marshall's 8 slaps was the most iconic? Rank them below 👇\n\n#himym #slapbet #marshalleriksen #barneystinson #howimetyourmother",
        "first_comment": "Slap #2 (Thanksgiving with the piano song) is untouchable. What's your ranking?",
        "slides": [
            {
                "type": "cover",
                "tag": "HOW I MET YOUR MOTHER",
                "eyebrow": "TELEVISION HISTORY",
                "title": "All Slaps in the HIMYM Slap Bet Ranked by Damage",
                "subtitle": "Slap Bet Commissioner Lily Aldrin presided over 8 seasons of pure terror. Ranked worst to best.",
                "preview_quote": "The greatest running gag in sitcom history."
            },
            {
                "type": "ranking",
                "badge": "#05 — THE DUCKY TIE SPECIAL",
                "headline": "Slap #5: The Mid-Monologue Interruption",
                "quote": "\"That's one!\"",
                "body": "Barney was in the middle of an arrogant speech about wearing the Ducky Tie when Marshall simply stood up and delivered a thunderous strike across the room without saying a single word.",
                "takeaway": "ELEMENT OF SURPRISE: 9.1 / 10",
                "debate_prompt": "Did the Ducky Tie make Barney lose his mind?"
            },
            {
                "type": "ranking",
                "badge": "#04 — THE INAUGURAL STRIKE",
                "headline": "Slap #1: Robin Sparkles Revealed",
                "quote": "\"Slap Bet countdown has officially begun.\"",
                "body": "The moment Barney prematurely slapped Marshall thinking Robin did adult films, Lily granted Marshall 5 slaps with no expiration date. The very first slap shook MacLaren's Pub to its core.",
                "takeaway": "HISTORIC IMPACT: 8.8 / 10",
                "debate_prompt": "Was Robin Sparkles the best reveal on HIMYM?"
            },
            {
                "type": "ranking",
                "badge": "#03 — THE SHANGHAI ODYSSEY",
                "headline": "Slap #7: The Slappointment in Chongqing",
                "quote": "\"The slap of a thousand exploding suns.\"",
                "body": "Marshall concocted an entire fictitious martial arts backstory about training under Boyz II Men in China to master the slap. Completely absurd, utterly cinematic, and intensely satisfying.",
                "takeaway": "CINEMATIC RATING: 9.4 / 10",
                "debate_prompt": "Was the training flashback the funniest episode?"
            },
            {
                "type": "ranking",
                "badge": "#02 — THE WEDDING CURE",
                "headline": "Slap #8: The Final Slap That Saved Barney",
                "quote": "\"I just needed you to be calm.\"",
                "body": "Barney was hyperventilating 20 minutes before walking down the aisle with Robin. Marshall delivered the 8th and final slap not out of malice, but to snap his best friend out of a panic attack.",
                "takeaway": "EMOTIONAL WEIGHT: 9.6 / 10",
                "debate_prompt": "Was the final slap wholesome or brutal?"
            },
            {
                "type": "ranking",
                "badge": "#01 — SLAPSGIVING I",
                "headline": "Slap #2: 'You Just Got Slapped' Debut",
                "quote": "\"What is this feeling that's put you in your place? A face full of crazy slapped all over your face.\"",
                "body": "The gold standard. Marshall built an actual website countdown clock, terrorized Barney for 3 weeks, delivered the slap at Thanksgiving dinner, and sat down at the piano to sing the greatest ballad ever recorded.",
                "takeaway": "PERFECTION: 10 / 10",
                "debate_prompt": "Is 'You Just Got Slapped' the best sitcom song ever?"
            },
            {
                "type": "cta",
                "tag": "SLAP BET VERDICT",
                "headline": "Which slap was the all-time greatest?",
                "debate_question": "Did Barney deserve all 8 slaps? Drop your favorite moment in the comments!",
                "comment_cta": "Comment your favorite slap number below 👇",
                "save_cta": "Save this post for Thanksgiving rewatches",
                "share_cta": "Send this to someone you owe a slap bet to",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_06_unpopular_tbbt_opinions",
        "title": "5 Unpopular TBBT Opinions That Fans Refuse to Admit",
        "theme": "crimson_debate",
        "show": "The Big Bang Theory",
        "category": "Hot Takes",
        "status": "backlog",
        "caption": "Sitcom fans hate admitting these, but rewatching seasons 1-12 makes them undeniable. Which of these hot takes do you agree with? Debate below 👇\n\n#tbbt #bigbangtheory #sheldoncooper #penny #sitcomopinions",
        "first_comment": "Take #1 usually starts wars in the comments. Prove me wrong!",
        "slides": [
            {
                "type": "cover",
                "tag": "THE BIG BANG THEORY",
                "eyebrow": "UNPOPULAR OPINIONS",
                "title": "5 Unpopular TBBT Opinions Fans Refuse to Admit",
                "subtitle": "We rewatched all 279 episodes. Some uncomfortable truths became impossible to ignore.",
                "preview_quote": "Number 1 will upset half the fanbase."
            },
            {
                "type": "ranking",
                "badge": "HOT TAKE #01",
                "headline": "Leonard was more toxic in relationships than Penny.",
                "quote": "\"Leonard constantly weaponized his own insecurity to guilt-trip Penny into staying.\"",
                "body": "Fans always accused Penny of taking Leonard for granted, but Leonard repeatedly cheated on Priya, kissed another woman on the North Sea expedition, and undermined Penny's career independence whenever she gained confidence.",
                "takeaway": "CONTROVERSY: 9.8 / 10",
                "debate_prompt": "Was Leonard actually the toxic partner?"
            },
            {
                "type": "ranking",
                "badge": "HOT TAKE #02",
                "headline": "Raj ending up single was the best writing decision.",
                "quote": "\"Raj needed to learn to love himself before forcing a fairytale ending.\"",
                "body": "Fans complained that Raj was the only one without a spouse in the finale. But Raj spent 11 seasons being desperately co-dependent and chasing validation. Ending content with his friends showed real personal maturity.",
                "takeaway": "WRITING SCORE: 9.2 / 10",
                "debate_prompt": "Should Raj have married Anu or stayed single?"
            },
            {
                "type": "ranking",
                "badge": "HOT TAKE #03",
                "headline": "Amy was the true comedic engine of Seasons 5 to 12.",
                "quote": "\"Mayim Bialik carried the comedic timing of the later seasons on her back.\"",
                "body": "When the original four guys started recycling nerd tropes, Amy's aggressive unhinged loyalty, tiara obsession, and dry scientific comebacks refreshed the entire dynamic of the show.",
                "takeaway": "COMEDY MVP: 9.5 / 10",
                "debate_prompt": "Was Amy funnier than Penny in the later years?"
            },
            {
                "type": "ranking",
                "badge": "HOT TAKE #04",
                "headline": "Howard had the single best character arc on TV.",
                "quote": "\"From a creepy magician in turtleneck sweaters to the best dad and husband on the show.\"",
                "body": "No character evolved more. Howard went from an unbearable pickup artist to a literal astronaut, a devoted son caring for Mrs. Wolowitz, and the most patient family man in Pasadena.",
                "takeaway": "GROWTH SCORE: 10 / 10",
                "debate_prompt": "Did Howard surpass Leonard as the better friend?"
            },
            {
                "type": "ranking",
                "badge": "HOT TAKE #05",
                "headline": "Sheldon's Nobel speech saved the entire series finale.",
                "quote": "\"In my way, I love you all. Thank you.\"",
                "body": "Sitcom finales usually crash and burn under fan expectations. Sheldon acknowledging that his genius was useless without his six friends gave 12 years of character development the exact emotional payoff it earned.",
                "takeaway": "FINALE SCORE: 9.7 / 10",
                "debate_prompt": "Did you cry during Sheldon's Nobel speech?"
            },
            {
                "type": "cta",
                "tag": "TIME TO ARGUE",
                "headline": "Which unpopular take do you disagree with?",
                "debate_question": "Drop your vote for the most controversial take, or add your own unpopular opinion in the comments!",
                "comment_cta": "Comment your hot take below 👇",
                "save_cta": "Save this post to share with other sitcom fans",
                "share_cta": "Share this with a TBBT super-fan",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_07_barney_vs_sheldon_rules",
        "title": "Barney vs Sheldon: Whose Life Rules Are More Insane?",
        "theme": "himym_yellow",
        "show": "Sitcom Vault",
        "category": "Crossover Debate",
        "status": "backlog",
        "caption": "The Roommate Agreement vs The Bro Code. Sheldon Cooper vs Barney Stinson. Who would drive you insane faster in real life? Settle the debate below 👇\n\n#sheldoncooper #barneystinson #tbbt #himym #sitcomdebate",
        "first_comment": "Sheldon's rules are legally binding. Barney's are emotionally exhausting. Who wins?",
        "slides": [
            {
                "type": "cover",
                "tag": "THE ULTIMATE SITCOM SHOWDOWN",
                "eyebrow": "WHO IS MORE UNHINGED?",
                "title": "Barney vs Sheldon: Whose Life Rules Are More Insane?",
                "subtitle": "Both men wrote 200-page manifestos dictating how their friends must behave.",
                "preview_quote": "The Roommate Agreement vs The Bro Code."
            },
            {
                "type": "ranking",
                "badge": "ROUND 1 — LIVING SPACE",
                "headline": "Sheldon's Apartment Rules vs Barney's Fortress",
                "quote": "\"Strict bathroom schedules vs a master bedroom with secret escape traps.\"",
                "body": "Sheldon regulates the thermostat to 72°F and enforces designated bathroom hours. Barney installed two-way mirrors, a life-sized Stormtrooper, and a bed that automatically ejects guests at sunrise.",
                "takeaway": "WINNER: BARNEY (Way more chaotic)",
                "debate_prompt": "Which apartment could you actually sleep in?"
            },
            {
                "type": "ranking",
                "badge": "ROUND 2 — DRESS CODE",
                "headline": "Sheldon's Superhero Tees vs Barney's 24/7 Suits",
                "quote": "\"Vintage Flash shirts vs bespoke Italian wool for every conceivable occasion.\"",
                "body": "Sheldon wears two shirts at once (long sleeve under short sleeve) and refuses anything with irritating tags. Barney threatens violence if anyone wears denim in his presence.",
                "takeaway": "WINNER: SHELDON (Comfort over pretense)",
                "debate_prompt": "Suit up every day or Flash tee every day?"
            },
            {
                "type": "ranking",
                "badge": "ROUND 3 — ROMANCE PROTOCOLS",
                "headline": "Relationship Agreement vs The Playbook",
                "quote": "\"Scheduled hand-holding clauses vs 50 fictitious identity schemes.\"",
                "body": "Sheldon drafted a 31-page legal contract for Amy specifying anniversary gift protocols. Barney wrote an encyclopedia of outrageous psychological manipulation.",
                "takeaway": "WINNER: TIE (Both belong in therapy)",
                "debate_prompt": "Which document is more dangerous?"
            },
            {
                "type": "ranking",
                "badge": "ROUND 4 — FOOD & SCHEDULE",
                "headline": "Pizza Night Schedules vs 2 AM Bar Crawls",
                "quote": "\"Tuesday is Big Boy night vs 'Legendary' nights that end in New Jersey.\"",
                "body": "Sheldon has an exact meal for all 7 days of the week, down to the exact dipping sauce. Barney forces the group out until 4 AM to chase mythological rooftop parties.",
                "takeaway": "WINNER: SHELDON (Predictability wins)",
                "debate_prompt": "Are you a scheduled eater or an impulsive partyer?"
            },
            {
                "type": "ranking",
                "badge": "ROUND 5 — ENFORCEMENT",
                "headline": "Legal Blackmail vs Relentless Guilt",
                "quote": "\"Sheldon cites landlord clauses; Barney claims friendship betrayal.\"",
                "body": "Sheldon will report you to the building board, turn off your Wi-Fi, and call your mother. Barney will high-five you into submission and make you wear a ducky tie for a year.",
                "takeaway": "THE FINAL VERDICT",
                "debate_prompt": "Who would you rather have as a roommate?"
            },
            {
                "type": "cta",
                "tag": "CAST YOUR VOTE",
                "headline": "Who has the more insane rules for life?",
                "debate_question": "If you had to live with one for an entire year, are you picking Sheldon Cooper or Barney Stinson? Tell us below!",
                "comment_cta": "Comment 'SHELDON' or 'BARNEY' below 👇",
                "save_cta": "Save this post for your next debate night",
                "share_cta": "Share with someone who loves both shows",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_08_himym_right_vs_wrong",
        "title": "5 Harsh Truths HIMYM Got Right About Your 20s",
        "theme": "himym_yellow",
        "show": "How I Met Your Mother",
        "category": "Life Lessons",
        "status": "backlog",
        "caption": "How I Met Your Mother was disguised as a comedy, but these 5 harsh realities hit way too close to home. Which lesson hit you the hardest? 👇\n\n#himym #howimetyourmother #lifelessons #tedmosby #sitcom",
        "first_comment": "Truth #1 is undefeated. Whenever I stay out past 2 AM, disaster strikes.",
        "slides": [
            {
                "type": "cover",
                "tag": "HOW I MET YOUR MOTHER",
                "eyebrow": "REALITY CHECK",
                "title": "5 Harsh Truths HIMYM Got Right About Your 20s",
                "subtitle": "Underneath the yellow umbrellas and laser tag, the writers understood adulthood better than anyone.",
                "preview_quote": "Truth #1 has never been proven wrong."
            },
            {
                "type": "ranking",
                "badge": "HARSH TRUTH #01",
                "headline": "\"Nothing good happens after 2 AM.\"",
                "quote": "\"When 2 AM comes around, just go to sleep. Nothing good ever happens.\"",
                "body": "Ted's mom was undefeated. Every bad text, disastrous hookup, ruined friendship, and questionable decision across all 9 seasons happened between 2:00 AM and sunrise.",
                "takeaway": "UNIVERSAL LAW: 100% ACCURATE",
                "debate_prompt": "Has anything good EVER happened to you after 2 AM?"
            },
            {
                "type": "ranking",
                "badge": "HARSH TRUTH #02",
                "headline": "Your friend group inevitably drifts apart.",
                "quote": "\"You can't cling to the past, because no matter how tightly you hold on, it's already gone.\"",
                "body": "The scene in season 9 where Robin looks at the MacLaren's booth and realizes they aren't 27 anymore was devastating. People get married, have kids, move away, and the bar booth empties.",
                "takeaway": "EMOTIONAL DAMAGE: MAXIMUM",
                "debate_prompt": "Did your college friend group stay together?"
            },
            {
                "type": "ranking",
                "badge": "HARSH TRUTH #03",
                "headline": "Grand romantic gestures cannot force destiny.",
                "quote": "\"You can't talk someone into loving you with a blue French horn.\"",
                "body": "Ted spent 8 seasons stealing instruments, making it rain, and staging elaborate surprises for women who simply didn't want the same future. Timing and mutual desire trump passion every time.",
                "takeaway": "REALITY CHECK: 9.6 / 10",
                "debate_prompt": "Was Ted romantic or desperate?"
            },
            {
                "type": "ranking",
                "badge": "HARSH TRUTH #04",
                "headline": "Dating the 'almost' person hurts worse than the wrong one.",
                "quote": "\"If you have to think about whether you love someone, you already know the answer.\"",
                "body": "Victoria was sweet, smart, and loved Ted. But she was the 'almost' person. Settling for someone who is 90% right leaves a void that ruins both people.",
                "takeaway": "RELATIONSHIP TRUTH: 9.4 / 10",
                "debate_prompt": "Should Ted have married Victoria in Germany?"
            },
            {
                "type": "ranking",
                "badge": "HARSH TRUTH #05",
                "headline": "The 'Front Porch Test' is real.",
                "quote": "\"True friends are the ones you still want playing bridge with you when you're 80.\"",
                "body": "Lily measured every partner by whether she could picture them sitting together on a front porch in old age. Surface fun fades; deep compatibility lasts decades.",
                "takeaway": "WISDOM SCORE: 10 / 10",
                "debate_prompt": "Who in your life passes the front porch test?"
            },
            {
                "type": "cta",
                "tag": "SHARE YOUR STORY",
                "headline": "Which life lesson hit you the hardest?",
                "debate_question": "Did HIMYM change how you look at friendships and dating? Drop your perspective in the comments below!",
                "comment_cta": "Comment your most relatable HIMYM quote",
                "save_cta": "Save this post for when you need perspective",
                "share_cta": "Send this to your lifelong best friend",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_09_roommate_agreement_clauses",
        "title": "The 5 Most Ridiculous Roommate Agreement Clauses",
        "theme": "tbbt_sheldon",
        "show": "The Big Bang Theory",
        "category": "Trivia",
        "status": "backlog",
        "caption": "Sheldon forced Leonard to sign a legal binding document, and some of these clauses are actual criminal comedy. Which clause would make you move out instantly? 👇\n\n#roommateagreement #sheldoncooper #tbbt #bigbangtheory #leonard",
        "first_comment": "Clause 3 alone proves Sheldon was living in an alternate comic book universe. Which would you break first?",
        "slides": [
            {
                "type": "cover",
                "tag": "THE BIG BANG THEORY",
                "eyebrow": "LEGAL ABSURDITY",
                "title": "The 5 Most Ridiculous Roommate Agreement Clauses",
                "subtitle": "Leonard Hofstadter signed away all human rights on September 22, 2003.",
                "preview_quote": "Clause #5 is legally binding in case of apocalypse."
            },
            {
                "type": "ranking",
                "badge": "SECTION 9 — KAIJU CONTINGENCY",
                "headline": "The Godzilla Protocol",
                "quote": "\"In the event of an attack by Godzilla, Leonard is responsible for evacuating Sheldon's mint condition comic books.\"",
                "body": "Leonard must abandon his own possessions and guarantee the preservation of Sheldon's Flash #123 issue before fleeing the greater Pasadena metropolitan area.",
                "takeaway": "ABSURDITY: 9.3 / 10",
                "debate_prompt": "Would you save Sheldon's comics from Godzilla?"
            },
            {
                "type": "ranking",
                "badge": "SECTION 74 — QUANTUM PARADOX",
                "headline": "The Time Travel Clause",
                "quote": "\"If either roommate invents a time machine, their first stop must be exactly five seconds from right now.\"",
                "body": "Sheldon sat silently waiting for five seconds after Leonard signed. When no future version of either appeared, Sheldon sighed and muttered: 'Well, that's disappointing.'",
                "takeaway": "SCIENTIFIC RIGOR: 10 / 10",
                "debate_prompt": "Did Sheldon actually believe this would work?"
            },
            {
                "type": "ranking",
                "badge": "SECTION 27 — CLIMATE CONTROL",
                "headline": "The 72-Degree Mandate",
                "quote": "\"The thermostat shall remain at precisely 72 degrees Fahrenheit at all times. Adjustments constitute breach of lease.\"",
                "body": "Leonard was forced to wear winter coats indoors during summer and strip down in winter because Sheldon calculated 72°F as the ideal human metabolic balance.",
                "takeaway": "TYRANNY RATING: 9.8 / 10",
                "debate_prompt": "What is the perfect room temperature in your house?"
            },
            {
                "type": "ranking",
                "badge": "SECTION 12 — CHAUFFEUR PROTOCOL",
                "headline": "The Mandatory Medical Chauffeur",
                "quote": "\"Leonard must drive Sheldon to the dentist, dermatologist, and model train store regardless of professional conflicts.\"",
                "body": "Because Sheldon refused to get a driver's license for 10 seasons, Leonard was essentially an unpaid Pasadena Uber driver on call 24 hours a day.",
                "takeaway": "PATIENCE SCORE: 10 / 10",
                "debate_prompt": "Why didn't Leonard just force Sheldon to take the bus?"
            },
            {
                "type": "ranking",
                "badge": "SECTION 209 — THE UNDEAD CLAUSE",
                "headline": "The Zombie Apocalypse Protocol",
                "quote": "\"If Sheldon is bitten by a zombie, Leonard is legally obligated to terminate him immediately.\"",
                "body": "However, if Leonard is bitten, Sheldon is allowed to preserve him in the bathtub for laboratory research into neural decay. The double standard was glorious.",
                "takeaway": "LOYALTY SCORE: ZERO",
                "debate_prompt": "Would you keep your roommate in the bathtub?"
            },
            {
                "type": "cta",
                "tag": "ROOMMATE VERDICT",
                "headline": "Could you survive 30 days living with Sheldon?",
                "debate_question": "Would you sign Sheldon's Roommate Agreement for free rent in California? Yes or No? Drop your answer below!",
                "comment_cta": "Comment 'YES' or 'NO' below 👇",
                "save_cta": "Save this post to test your roommate",
                "share_cta": "Send this to your current roommate right now",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_10_robin_dating_test",
        "title": "The Robin Scherbatsky Compatibility Test",
        "theme": "midnight_purple",
        "show": "How I Met Your Mother",
        "category": "Quiz & Humor",
        "status": "backlog",
        "caption": "Could you survive one month dating Robin Scherbatsky, or would you fold on date number one like Ted? Check your score below 👇\n\n#robinscherbatsky #himym #howimetyourmother #sitcomquiz #datingrules",
        "first_comment": "Rule 1 alone filters out 90% of people. Can you handle 5 dogs in a studio apartment?",
        "slides": [
            {
                "type": "cover",
                "tag": "HOW I MET YOUR MOTHER",
                "eyebrow": "SURVIVAL TEST",
                "title": "The Robin Scherbatsky Compatibility Test",
                "subtitle": "Five non-negotiable rules for dating television's most fiercely independent news anchor.",
                "preview_quote": "Ted Mosby failed on Rule #2 within 4 hours."
            },
            {
                "type": "ranking",
                "badge": "REQUIREMENT #01",
                "headline": "The Five Dogs Tolerance Test",
                "quote": "\"All five dogs sleep on the bed, and each is an ex-boyfriend trophy.\"",
                "body": "Can you live in a one-bedroom apartment surrounded by a Dalmatian, Beagle, and three mixed breeds while knowing each one was gifted by a previous lover?",
                "takeaway": "DOG SCORE: 8.5 / 10",
                "debate_prompt": "Could you share a bed with five large dogs?"
            },
            {
                "type": "ranking",
                "badge": "REQUIREMENT #02",
                "headline": "The 'No I Love You' Rule",
                "quote": "\"If you say 'I love you' before month six, the window slams shut forever.\"",
                "body": "Ted said it on night one and got banished to the friend zone for an entire year. Robin requires complete emotional breathing room before committing.",
                "takeaway": "EMOTIONAL PACE: ICE COLD",
                "debate_prompt": "How soon is too soon to say 'I love you'?"
            },
            {
                "type": "ranking",
                "badge": "REQUIREMENT #03",
                "headline": "Canadian Patriotism Reverence",
                "quote": "\"Vancouver Canucks, curling, and Tim Hortons are holy ground.\"",
                "body": "You cannot make fun of Canadian currency, bagged milk, or Canadian Thanksgiving. And whatever you do, never mention the mall.",
                "takeaway": "HERITAGE RESPECT: MANDATORY",
                "debate_prompt": "Did Robin Sparkles rule the 90s Canadian charts?"
            },
            {
                "type": "ranking",
                "badge": "REQUIREMENT #04",
                "headline": "Scotch & Cigar Proficiency",
                "quote": "\"She drinks 35-year Glen McKenna neat and shoots cigars at the gun range.\"",
                "body": "If your idea of a romantic evening is fruity cocktails and sweet wine, Robin will eat you alive. She wants someone who can hang at MacLaren's until last call.",
                "takeaway": "TOUGHNESS SCORE: 9.7 / 10",
                "debate_prompt": "Can you hold your own with single-malt scotch?"
            },
            {
                "type": "ranking",
                "badge": "REQUIREMENT #05",
                "headline": "Career Always Comes First",
                "quote": "\"Tokyo, Moscow, Buenos Aires. The job goes where the news breaks.\"",
                "body": "Robin won't abandon a prime-time anchor audition for an anniversary dinner. You have to be secure enough to support an ambitious partner who travels the globe.",
                "takeaway": "AMBITION: 10 / 10",
                "debate_prompt": "Was Robin right to prioritize her career over marriage?"
            },
            {
                "type": "cta",
                "tag": "TEST RESULTS",
                "headline": "Did you pass the Robin Scherbatsky Test?",
                "debate_question": "Could you date Robin, or are you too romantic like Ted? Drop your honest score below!",
                "comment_cta": "Comment how many rules you passed (1-5)",
                "save_cta": "Save this quiz to challenge your friends",
                "share_cta": "Share with someone who loves Robin Scherbatsky",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_11_howard_character_arc",
        "title": "Howard Wolowitz: From Creep to Best Husband on TV?",
        "theme": "emerald_trivia",
        "show": "The Big Bang Theory",
        "category": "Character Arc",
        "status": "backlog",
        "caption": "Howard Wolowitz started as the most unhinged character in sitcom history and ended up as the gold standard of partnership. Did he have the best arc on TBBT? 👇\n\n#howardwolowitz #tbbt #bigbangtheory #bernadetterostenkowski #charactergrowth",
        "first_comment": "His song for Bernadette in the hospital is still the purest moment on television. Change my mind!",
        "slides": [
            {
                "type": "cover",
                "tag": "THE BIG BANG THEORY",
                "eyebrow": "CHARACTER TRANSFORMATION",
                "title": "Howard Wolowitz: From Creep to Best Husband on TV?",
                "subtitle": "In season 1, he was borderline unwatchable. By season 12, he was the heart of the show.",
                "preview_quote": "The single greatest evolution in sitcom history."
            },
            {
                "type": "ranking",
                "badge": "STAGE 1 — THE DARK AGES",
                "headline": "Seasons 1-3: The Eye-Watering Pickup Lines",
                "quote": "\"Eyebrow wiggles, velvet dickies, and robotic arm incidents.\"",
                "body": "Howard was designed as pure comic relief: an overconfident, sleazy mama's boy living in his childhood bedroom with zero boundaries and questionable gadgets.",
                "takeaway": "CRINGE LEVEL: OFF THE CHARTS",
                "debate_prompt": "Did you find Season 1 Howard funny or creepy?"
            },
            {
                "type": "ranking",
                "badge": "STAGE 2 — THE BERNADETTE EFFECT",
                "headline": "Season 4: Finding Someone Who Saw Through the Act",
                "quote": "\"Bernadette didn't fix him; she made him want to fix himself.\"",
                "body": "Meeting Bernadette was Howard's turning point. For the first time, he cared about another person's feelings more than his own desperate ego.",
                "takeaway": "TURNING POINT: 9.2 / 10",
                "debate_prompt": "Did Bernadette save Howard's life?"
            },
            {
                "type": "ranking",
                "badge": "STAGE 3 — THE FINAL FRONTIER",
                "headline": "Season 5: Flying to the International Space Station",
                "quote": "\"Fruit Loops conquered his fears and went to space for real.\"",
                "body": "He faced his mother's screaming, Sheldon's mocking, and terrifying G-forces to achieve his lifelong dream as an aerospace engineer before his wedding day.",
                "takeaway": "ASTRONAUT HERO: 9.8 / 10",
                "debate_prompt": "Was Howard's space mission the coolest TBBT storyline?"
            },
            {
                "type": "ranking",
                "badge": "STAGE 4 — LOSS AND MATURITY",
                "headline": "Season 8: Honoring Mrs. Wolowitz",
                "quote": "\"She was a wonderful mother to me, and she loved you so much.\"",
                "body": "When Carol Ann Susi passed away, the show gave Mrs. Wolowitz a poignant farewell. Howard stepping up to feed her last batch of food to his friends showed deep maturity.",
                "takeaway": "EMOTIONAL WEIGHT: 10 / 10",
                "debate_prompt": "Did you cry during Mrs. Wolowitz's tribute episode?"
            },
            {
                "type": "ranking",
                "badge": "STAGE 5 — THE DEVOTED FATHER",
                "headline": "Seasons 10-12: The Most Grounded Man in Pasadena",
                "quote": "\"Halley and Michael had the most loving, present dad imaginable.\"",
                "body": "Howard happily took on house chores, supported Bernadette's executive career, built magic tricks for his kids, and supported Sheldon through the Nobel ceremony.",
                "takeaway": "GOLD STANDARD: 10 / 10",
                "debate_prompt": "Did Howard become a better husband than Leonard?"
            },
            {
                "type": "cta",
                "tag": "COMMUNITY VOTE",
                "headline": "Did Howard have the best arc on the show?",
                "debate_question": "Who had better character growth: Howard Wolowitz or Sheldon Cooper? Cast your vote below!",
                "comment_cta": "Comment 'HOWARD' or 'SHELDON' below 👇",
                "save_cta": "Save this post to appreciate Howard's journey",
                "share_cta": "Share with a Big Bang Theory fan",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_12_2am_rule_tested",
        "title": "The 'Nothing Good Happens After 2 AM' Rule Tested",
        "theme": "crimson_debate",
        "show": "How I Met Your Mother",
        "category": "Life Lessons & Humor",
        "status": "backlog",
        "caption": "Ted Mosby's mom had one rule: 'When 2 AM comes around, just go to sleep.' Every time the HIMYM gang broke it, tragedy followed. Case studies breakdown below 👇\n\n#himym #howimetyourmother #2amrule #tedmosby #lifelessons",
        "first_comment": "Case Study #1 is the ultimate warning to anyone who thinks late-night calls are a good idea. Thoughts?",
        "slides": [
            {
                "type": "cover",
                "tag": "HOW I MET YOUR MOTHER",
                "eyebrow": "EMPIRICAL PROOF",
                "title": "The 'Nothing Good Happens After 2 AM' Rule Tested",
                "subtitle": "Mrs. Mosby's undefeated law of human behavior tested across 4 real television disasters.",
                "preview_quote": "Case Study #1 broke hearts across millions of screens."
            },
            {
                "type": "ranking",
                "badge": "CASE STUDY 01",
                "headline": "Ted Visiting Robin While Dating Victoria",
                "quote": "\"Robin invited him over to 'make juice' at 2:15 AM.\"",
                "body": "Ted convinced himself it was innocent friendship. Within 30 minutes, he lied about breaking up with Victoria, kissed Robin, Victoria called, and he lost both women in one night.",
                "takeaway": "DISASTER LEVEL: TOTAL HEARTBREAK",
                "debate_prompt": "Was Ted's lie to Robin the worst thing he did?"
            },
            {
                "type": "ranking",
                "badge": "CASE STUDY 02",
                "headline": "Barney's Midnight Laser Tag Ambush",
                "quote": "\"Sneaking into a kids' arena after midnight never ends with a trophy.\"",
                "body": "Barney thought staying up past 2 AM to recruit teenagers for a secret laser tag tournament was genius. He ended up banned from the facility and questioned by security.",
                "takeaway": "CHAOS RATING: 8.9 / 10",
                "debate_prompt": "Why was Barney so obsessed with laser tag?"
            },
            {
                "type": "ranking",
                "badge": "CASE STUDY 03",
                "headline": "Marshall Eating the Ancient Car Gummy Bear",
                "quote": "\"A five-year-old candy found under a car seat at 2:40 AM.\"",
                "body": "On a long road trip, Marshall ignored biological safety and ate an ancient gummy bear wedged in the seatbelt slot. 45 minutes later, he had severe stomach poisoning on a dark highway.",
                "takeaway": "REGRET SCORE: 10 / 10",
                "debate_prompt": "Have you ever eaten floor food you instantly regretted?"
            },
            {
                "type": "ranking",
                "badge": "CASE STUDY 04",
                "headline": "Ted Buying a Dilapidated House at 2:30 AM",
                "quote": "\"Buying real estate with a bat problem in the dead of night.\"",
                "body": "Ted bid on an abandoned crumbling suburban house at a foreclosure auction without a roof inspection because he had a late-night existential panic about turning 30.",
                "takeaway": "FINANCIAL RISK: EXTREME",
                "debate_prompt": "Did Ted's fixer-upper house end up paying off?"
            },
            {
                "type": "ranking",
                "badge": "THE FINAL VERDICT",
                "headline": "Go to sleep. The law is undefeated.",
                "quote": "\"Decisions made after 2 AM are powered by exhaustion and delusion.\"",
                "body": "Whether it's texting an ex, making a massive purchase, or starting an argument: close the phone, set the alarm, and re-evaluate at 9:00 AM in daylight.",
                "takeaway": "SUCCESS RATE: 100%",
                "debate_prompt": "Will you follow the 2 AM rule tonight?"
            },
            {
                "type": "cta",
                "tag": "SHARE YOUR STORY",
                "headline": "What's the worst thing you did after 2 AM?",
                "debate_question": "Have you ever made a good decision after 2:00 AM? Tell us your funniest late-night story below!",
                "comment_cta": "Drop your 2 AM story in the comments 👇",
                "save_cta": "Save this post as a reminder for tonight",
                "share_cta": "Send this to your friend who texts you at 3 AM",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_13_tbbt_real_science",
        "title": "5 Real Physics Discoveries TBBT Actually Got Right",
        "theme": "tbbt_sheldon",
        "show": "The Big Bang Theory",
        "category": "Science Trivia",
        "status": "backlog",
        "caption": "The Big Bang Theory wasn't just throwing around fake nerd buzzwords. Real Nobel-winning physics was baked into every episode. Did you know Fact #2? 👇\n\n#tbbt #physics #sciencefacts #sheldoncooper #stephenhawking",
        "first_comment": "Professor David Saltzberg wrote every equation by hand on set. Total respect for the show!",
        "slides": [
            {
                "type": "cover",
                "tag": "THE BIG BANG THEORY",
                "eyebrow": "GENUINE GENIUS",
                "title": "5 Real Physics Discoveries TBBT Actually Got Right",
                "subtitle": "Behind the laugh tracks and comic books was a team of real world-class astrophysicists.",
                "preview_quote": "Fact #2 made television history within 48 hours."
            },
            {
                "type": "ranking",
                "badge": "SCIENCE FACT #01",
                "headline": "The Whiteboard Equations Were 100% Real",
                "quote": "\"Every single formula in Apartment 4A was verified by a UCLA physics professor.\"",
                "body": "Dr. David Saltzberg, professor of physics and astronomy at UCLA, was the show's science consultant. He ensured that whiteboard math matched genuine active academic research happening that exact month.",
                "takeaway": "ACCURACY: 100% LEGITIMATE",
                "debate_prompt": "Did you ever try to pause and solve the whiteboards?"
            },
            {
                "type": "ranking",
                "badge": "SCIENCE FACT #02",
                "headline": "The Higgs Boson Discovery Scripted in 48 Hours",
                "quote": "\"When CERN confirmed the God Particle in July 2012, TBBT writers scrambled.\"",
                "body": "The moment CERN announced the discovery of the Higgs Boson in Switzerland, the writers re-wrote dialogue and filmed Sheldon reacting to the real-world milestone within days of real broadcast.",
                "takeaway": "TIMELINESS: HISTORIC",
                "debate_prompt": "Did you follow the CERN Higgs Boson announcement?"
            },
            {
                "type": "ranking",
                "badge": "SCIENCE FACT #03",
                "headline": "Stephen Hawking Personally Checked Sheldon's Math",
                "quote": "\"Hawking appeared in 7 episodes and reviewed his own technical jokes.\"",
                "body": "When Sheldon submitted a paper to Hawking in Season 5, the math error Hawking pointed out was a real thermodynamic calculation blunder written specifically for the scene.",
                "takeaway": "LEGENDARY CAMEO: 10 / 10",
                "debate_prompt": "What was Hawking's best moment on the show?"
            },
            {
                "type": "ranking",
                "badge": "SCIENCE FACT #04",
                "headline": "Super-Asymmetry Is Based on Real String Theory",
                "quote": "\"A theoretical bridge connecting supersymmetry and spontaneous symmetry breaking.\"",
                "body": "The breakthrough that won Sheldon and Amy the Nobel Prize wasn't science-fiction jargon. Physicists consulted on the show constructed a plausible theoretical model connecting quantum mechanics and gravity.",
                "takeaway": "NOBEL CREDIBILITY: 9.9 / 10",
                "debate_prompt": "Could Super-Asymmetry win a real Nobel Prize?"
            },
            {
                "type": "ranking",
                "badge": "SCIENCE FACT #05",
                "headline": "Three Real Nobel Laureates Appeared on the Show",
                "quote": "\"Kip Thorne, George Smoot, and Frances Arnold all guest-starred.\"",
                "body": "How many sitcoms can boast that genuine Nobel Prize winners in Physics and Chemistry agreed to play themselves? The academic community loved and respected the show's scientific integrity.",
                "takeaway": "ACADEMIC PRESTIGE: UNMATCHED",
                "debate_prompt": "Did TBBT make science cool for a generation?"
            },
            {
                "type": "cta",
                "tag": "SCIENCE VAULT",
                "headline": "Did TBBT teach you any real science?",
                "debate_question": "Did watching Sheldon and Leonard spark your interest in physics, or did you only watch for the jokes? Tell us below!",
                "comment_cta": "Drop your favorite science moment below 👇",
                "save_cta": "Save this post for your next trivia night",
                "share_cta": "Share with someone who loves physics",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_14_ted_mosby_red_flags",
        "title": "5 Ted Mosby Red Flags We Ignored Because He's the Narrator",
        "theme": "crimson_debate",
        "show": "How I Met Your Mother",
        "category": "Character Breakdown",
        "status": "backlog",
        "caption": "Ted Mosby told his teenage kids every detail of his 20s, but looking back without rose-tinted glasses... Ted was dangerously chaotic. Which red flag was the worst? 👇\n\n#tedmosby #himym #howimetyourmother #sitcomdebate #redflags",
        "first_comment": "Breaking up with Natalie on her birthday TWICE seven years apart is actual supervillain behavior. Thoughts?",
        "slides": [
            {
                "type": "cover",
                "tag": "HOW I MET YOUR MOTHER",
                "eyebrow": "UNCOMFORTABLE TRUTHS",
                "title": "5 Ted Mosby Red Flags We Ignored Because He's the Narrator",
                "subtitle": "We cheered for him for 9 years. But in real life, you would run for the hills.",
                "preview_quote": "Red Flag #2 resulted in literal martial arts retaliation."
            },
            {
                "type": "ranking",
                "badge": "RED FLAG #01",
                "headline": "The Day-One 'I Love You' Obsession",
                "quote": "\"Saying the three sacred words before the appetizer has even digested.\"",
                "body": "Ted didn't fall in love with women; he fell in love with the fantasy of being married. Dropping 'I love you' on Robin on date one wasn't romantic—it was overwhelming emotional pressure.",
                "takeaway": "INTENSITY LEVEL: DANGEROUS",
                "debate_prompt": "Is confessing love on day one ever acceptable?"
            },
            {
                "type": "ranking",
                "badge": "RED FLAG #02",
                "headline": "Dumping Natalie on Her Birthday... Twice",
                "quote": "\"Seven years apart, at the exact same restaurant, on her exact birthday.\"",
                "body": "First he dumped her via answering machine on her birthday in college. Seven years later, he tracked her down, apologized, dated her for 3 weeks, and dumped her on her birthday AGAIN. She kicked him in the teeth, and she was right.",
                "takeaway": "CRUELTY SCORE: 10 / 10",
                "debate_prompt": "Did Natalie have the right to beat him up?"
            },
            {
                "type": "ranking",
                "badge": "RED FLAG #03",
                "headline": "Making Robin Give Up Her Dogs",
                "quote": "\"Hypocrisy at its absolute finest.\"",
                "body": "Ted demanded Robin give up her five beloved rescue dogs because they were gifts from ex-boyfriends. Meanwhile, Ted's apartment was filled with sentimental gifts, phone numbers, and memorabilia from every woman he ever dated.",
                "takeaway": "HYPOCRISY: 9.8 / 10",
                "debate_prompt": "Would you ever give away your pets for a partner?"
            },
            {
                "type": "ranking",
                "badge": "RED FLAG #04",
                "headline": "Telling His Kids Every Uncensored Detail",
                "quote": "\"Dad, why are you telling us about the time you had a threesome?\"",
                "body": "The entire framing of HIMYM is Ted holding his two teenage children hostage on a couch to tell them about every woman he slept with, bar brawl he started, and hangover he survived before meeting their mother.",
                "takeaway": "BOUNDARIES: ZERO",
                "debate_prompt": "Would you ever tell your kids your full dating history?"
            },
            {
                "type": "ranking",
                "badge": "RED FLAG #05",
                "headline": "Pining for Robin at Her Own Wedding",
                "quote": "\"Holding hands at the beach 24 hours before she marries your best friend.\"",
                "body": "Barney was Ted's closest friend alongside Marshall. Yet Ted spent Barney and Robin's wedding weekend looking for the locket, holding Robin's hand, and considering sabotaging the marriage.",
                "takeaway": "BRO CODE BREACH: CATASTROPHIC",
                "debate_prompt": "Was Ted out of line at Barney's wedding?"
            },
            {
                "type": "cta",
                "tag": "TED MOSBY VERDICT",
                "headline": "Is Ted Mosby romantic or secretly toxic?",
                "debate_question": "If your friend was dating someone like Ted, would you support them or tell them to run? Drop your vote below!",
                "comment_cta": "Comment 'ROMANTIC' or 'TOXIC' below 👇",
                "save_cta": "Save this post to debate your HIMYM friends",
                "share_cta": "Share with someone who defends Ted Mosby",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_15_amy_savage_comebacks",
        "title": "Amy Farrah Fowler's 5 Most Savage Comebacks",
        "theme": "emerald_trivia",
        "show": "The Big Bang Theory",
        "category": "Quotes & Comedy",
        "status": "backlog",
        "caption": "Everyone thought Sheldon was the master of insults, but Amy Farrah Fowler destroyed people with surgical precision. Which comeback was her absolute peak? 👇\n\n#amyfarrahfowler #tbbt #bigbangtheory #mayimbialik #sheldonandamy",
        "first_comment": "Comeback #3 to Bernadette had the entire live audience gasping. What's your favorite Amy line?",
        "slides": [
            {
                "type": "cover",
                "tag": "THE BIG BANG THEORY",
                "eyebrow": "SURGICAL WIT",
                "title": "Amy Farrah Fowler's 5 Most Savage Comebacks",
                "subtitle": "Mayim Bialik delivered some of the sharpest, most ruthless roasts in 12 seasons of television.",
                "preview_quote": "Comeback #3 left Bernadette completely speechless."
            },
            {
                "type": "ranking",
                "badge": "SAVAGE ROAST #01",
                "headline": "To Sheldon on Theoretical Physics vs Biology",
                "quote": "\"My field studies the organ that invented your field.\"",
                "body": "When Sheldon tried to demean neurobiology as mere 'squishy stamp-collecting' compared to theoretical physics, Amy dismantled his entire intellectual hierarchy in exactly eight words.",
                "takeaway": "INTELLECTUAL BURN: 10 / 10",
                "debate_prompt": "Did Amy win the science rivalry with that line?"
            },
            {
                "type": "ranking",
                "badge": "SAVAGE ROAST #02",
                "headline": "To Bernadette's Wedding Demands",
                "quote": "\"I will cut you, Bernadette. I will cut you deep.\"",
                "body": "Bernadette tried to micromanage the bridesmaid dress fitting and threaten Amy's position in the wedding party. Amy delivered this line with unblinking, deadpan Texas grit that silenced the entire room.",
                "takeaway": "FEAR FACTOR: 9.6 / 10",
                "debate_prompt": "Who is scarier when angry: Amy or Bernadette?"
            },
            {
                "type": "ranking",
                "badge": "SAVAGE ROAST #03",
                "headline": "To Penny on High School Popularity",
                "quote": "\"In high school, girls like you threw pennies at girls like me. Now you need my validation.\"",
                "body": "Amy never sugarcoated her painful childhood. When Penny asked if Amy was embarrassed by her nerdy habits, Amy turned the mirror right back onto social hierarchies with ruthless accuracy.",
                "takeaway": "REALITY CHECK: 9.4 / 10",
                "debate_prompt": "Was Amy and Penny's friendship genuine or one-sided?"
            },
            {
                "type": "ranking",
                "badge": "SAVAGE ROAST #04",
                "headline": "To Sheldon's Relationship Agreement Demands",
                "quote": "\"Please pass the butter.\"",
                "body": "Sheldon spent 15 minutes lecturing Amy on mandatory cuddling intervals and physical boundary schedules. Amy listened in complete stillness, waited for him to finish, and casually asked for dairy spread.",
                "takeaway": "DISMISSAL POWER: 10 / 10",
                "debate_prompt": "The power move of total indifference!"
            },
            {
                "type": "ranking",
                "badge": "SAVAGE ROAST #05",
                "headline": "To the University Admin Board",
                "quote": "\"I didn't marry Sheldon Cooper for his patience, and I didn't marry you for your budget approval.\"",
                "body": "When Caltech administrators tried to stall Amy's neural mapping grant, she stood her ground and reminded them that managing Sheldon at home made academic bureaucracy look like preschool.",
                "takeaway": "CONFIDENCE SCORE: 9.8 / 10",
                "debate_prompt": "Was Amy the strongest character on the show?"
            },
            {
                "type": "cta",
                "tag": "AMY'S COURT",
                "headline": "Is Amy the funniest character in later seasons?",
                "debate_question": "Did Amy Farrah Fowler carry Seasons 6-12 on her back? Yes or No? Drop your perspective below!",
                "comment_cta": "Comment 'YES' or 'NO' below 👇",
                "save_cta": "Save this post to appreciate Amy's genius",
                "share_cta": "Share with someone who loves Mayim Bialik",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_16_himym_worst_dates",
        "title": "Ranked: The 5 Most Disastrous Dates in HIMYM History",
        "theme": "himym_yellow",
        "show": "How I Met Your Mother",
        "category": "Comedy Ranking",
        "status": "backlog",
        "caption": "Ted Mosby went on dozens of dates, but these 5 were pure unadulterated nightmares. Which one would make you sprint out of the restaurant? 👇\n\n#himym #howimetyourmother #tedmosby #sitcomdates #funnytv",
        "first_comment": "Blah Blah introducing herself as 'a future bestselling author' was 10/10 cringe. What's your worst pick?",
        "slides": [
            {
                "type": "cover",
                "tag": "HOW I MET YOUR MOTHER",
                "eyebrow": "DATING DISASTERS",
                "title": "Ranked: The 5 Most Disastrous Dates in HIMYM History",
                "subtitle": "Ted Mosby endured dating trauma so you don't have to. Ranked from bad to catastrophic.",
                "preview_quote": "Date #1 ended in an actual hostage situation."
            },
            {
                "type": "ranking",
                "badge": "DISASTER #05",
                "headline": "The Blind Date with Jen (The Double Failure)",
                "quote": "\"Wait... we went on this exact same horrible date seven years ago!\"",
                "body": "Ted and Jen met on a blind date, hated every second of it, and slowly realized they had already been set up 7 years earlier and hated each other then for the exact same reasons. A masterclass in lack of self-awareness.",
                "takeaway": "CRINGE FACTOR: 8.8 / 10",
                "debate_prompt": "Have you ever accidentally dated someone twice?"
            },
            {
                "type": "ranking",
                "badge": "DISASTER #04",
                "headline": "Ted and 'Blah Blah'",
                "quote": "\"We met at a World of Warcraft auction... but she pretended it was cooking class.\"",
                "body": "She refused to admit they met on the internet, picked a fight with Lily, threw an appetizer at Barney, and spent 2 hours convinced everyone in the gang was secretly in love with Ted.",
                "takeaway": "PARANOIA SCORE: 9.2 / 10",
                "debate_prompt": "Did you ever figure out Blah Blah's real name? (It was Carol!)"
            },
            {
                "type": "ranking",
                "badge": "DISASTER #03",
                "headline": "Ted and Strawberry the Fruit Activist",
                "quote": "\"She wept over the tragic murder of an orange peel.\"",
                "body": "Ted wanted to impress an eco-conscious woman, but Strawberry took fruit advocacy so seriously that she screamed at the waiter for using paper napkins and demanded Ted apologize to a lemon.",
                "takeaway": "CHAOS RATING: 9.0 / 10",
                "debate_prompt": "Would you stay through dinner for Strawberry?"
            },
            {
                "type": "ranking",
                "badge": "DISASTER #02",
                "headline": "The 2-Minute Date with Stella",
                "quote": "\"Dinner, movie, dessert, and a goodnight kiss packed into 120 seconds.\"",
                "body": "Iconic, romantic, and beautifully shot. But looking back: it showed Stella had literally zero time for a relationship and foreshadowed the disastrous altar abandonment in Season 4.",
                "takeaway": "SWEET BUT DOOMED: 9.7 / 10",
                "debate_prompt": "Was Stella Ted's biggest mistake?"
            },
            {
                "type": "ranking",
                "badge": "DISASTER #01",
                "headline": "The Super Bowl Sensory Deprivation Date",
                "quote": "\"Trying to date while wearing noise-cancelling headphones and ski goggles.\"",
                "body": "Because Ted couldn't find out who won the Super Bowl before watching the recording, he took a date out while completely blindfolded and deaf to the world. A complete catastrophe.",
                "takeaway": "ABSURDITY: 10 / 10",
                "debate_prompt": "Could you avoid sports scores for 24 hours today?"
            },
            {
                "type": "cta",
                "tag": "DATING VAULT",
                "headline": "Which date was the biggest nightmare?",
                "debate_question": "What's the absolute worst date you've ever had in real life? Tell us your disaster story in the comments!",
                "comment_cta": "Drop your worst date story below 👇",
                "save_cta": "Save this post to laugh after a bad date",
                "share_cta": "Share with your single best friend",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_17_penny_smartest_moments",
        "title": "5 Times Penny Outsmarted the Entire Caltech Group",
        "theme": "tbbt_sheldon",
        "show": "The Big Bang Theory",
        "category": "Character Appreciation",
        "status": "backlog",
        "caption": "They had PhDs from Caltech, Princeton, and Cambridge. Penny had high school common sense. And in these 5 moments, she ran circles around all of them. Watch below 👇\n\n#penny #kaleycuoco #tbbt #bigbangtheory #streetvssmart",
        "first_comment": "Penny beating Leonard at 3D chess without knowing the rules is peak comedy. Who agrees?",
        "slides": [
            {
                "type": "cover",
                "tag": "THE BIG BANG THEORY",
                "eyebrow": "STREET SMARTS WIN",
                "title": "5 Times Penny Outsmarted the Entire Caltech Group",
                "subtitle": "They had doctorates in theoretical physics. She had life experience and intuition.",
                "preview_quote": "Moment #3 made Sheldon question his entire existence."
            },
            {
                "type": "ranking",
                "badge": "GENIUS MOMENT #01",
                "headline": "Dominating Halo 3 and Age of Conan",
                "quote": "\"You guys spent 4 years studying strategy. I just push the buttons that shoot things.\"",
                "body": "When Sheldon invited Penny to play Halo to fill a team spot, she mastered sniper rifles within 20 minutes, blew up Sheldon's avatar, and casually ate pizza while the guys stared in horror.",
                "takeaway": "GAMER RESPECT: 9.3 / 10",
                "debate_prompt": "Was Penny secretly the best gamer in Apartment 4A?"
            },
            {
                "type": "ranking",
                "badge": "GENIUS MOMENT #02",
                "headline": "Streamlining the 'Penny Blossoms' Factory",
                "quote": "\"Sheldon overcomplicated supply chains; Penny understood human workflow.\"",
                "body": "Sheldon turned Penny's hair accessory side-hustle into a totalitarian manufacturing prison with singing drills. Penny simplified the steps, boosted morale, and fulfilled a 1,000-unit rush order.",
                "takeaway": "BUSINESS ACUMEN: 9.5 / 10",
                "debate_prompt": "Who would you rather work for: Penny or Sheldon?"
            },
            {
                "type": "ranking",
                "badge": "GENIUS MOMENT #03",
                "headline": "Checkmating Leonard in Three-Dimensional Chess",
                "quote": "\"Wait... did I win? Is the horsie not supposed to jump over the little castle?\"",
                "body": "Leonard spent an hour explaining the multidimensional quantum chess board. Penny made two casual moves based on instinct, cornered Leonard's king, and checkmated him without breaking a sweat.",
                "takeaway": "HUMILIATION: MAXIMUM",
                "debate_prompt": "Was Penny a secret natural chess prodigy?"
            },
            {
                "type": "ranking",
                "badge": "GENIUS MOMENT #04",
                "headline": "Crushing Pharmaceutical Sales",
                "quote": "\"While the boys hid in labs, Penny read body language and made bank.\"",
                "body": "Penny realized that selling medicine isn't about memorizing chemical bonds—it's about empathy, charm, and trust. Within 12 months, she was the top-earning rep at Bernadette's pharmaceutical firm.",
                "takeaway": "FINANCIAL SUCCESS: 10 / 10",
                "debate_prompt": "Was sales Penny's true calling all along?"
            },
            {
                "type": "ranking",
                "badge": "GENIUS MOMENT #05",
                "headline": "Managing Sheldon Better Than His Own Mother",
                "quote": "\"Penny knew how to speak Sheldon without letting him walk over her.\"",
                "body": "Leonard caved to Sheldon's tantrums; Amy tiptoed around his phobias. Penny simply gave him hot tea, sang Soft Kitty, called him out on his nonsense, and treated him like a normal human being.",
                "takeaway": "EMOTIONAL GENIUS: 10 / 10",
                "debate_prompt": "Was Penny the best influence on Sheldon's life?"
            },
            {
                "type": "cta",
                "tag": "THE VERDICT",
                "headline": "Who is the real genius of the apartment?",
                "debate_question": "Street smarts (Penny) vs Book smarts (Leonard & Sheldon). Which one gets you further in the real world? Drop your take below!",
                "comment_cta": "Comment 'STREET' or 'BOOK' below 👇",
                "save_cta": "Save this post to celebrate Penny",
                "share_cta": "Share with someone who loves Kaley Cuoco",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_18_playbook_plays_now",
        "title": "5 Plays from Barney's Playbook That Aged Horribly",
        "theme": "crimson_debate",
        "show": "How I Met Your Mother",
        "category": "Comedy Breakdown",
        "status": "backlog",
        "caption": "Barney Stinson's Playbook was legendary in 2008, but in 2026? Almost all of them would get you escorted out by police. Ranked worst to most unhinged 👇\n\n#theplaybook #barneystinson #himym #howimetyourmother #sitcomhumor",
        "first_comment": "The 'Mrs. Stinsfire' play still makes me laugh and cringe simultaneously. Which play was peak absurdity?",
        "slides": [
            {
                "type": "cover",
                "tag": "HOW I MET YOUR MOTHER",
                "eyebrow": "PLAYBOOK AUDIT",
                "title": "5 Plays from Barney's Playbook That Aged Horribly",
                "subtitle": "Barney called it art. Today's legal system would call it multiple class-action lawsuits.",
                "preview_quote": "Play #5 somehow worked as an actual proposal."
            },
            {
                "type": "ranking",
                "badge": "PLAY #01",
                "headline": "The 'Lorenzo von Matterhorn'",
                "quote": "\"Creating entire fake Wikipedia pages and medical journals for a pickup.\"",
                "body": "Barney spent days building fake search engine results, fraudulent balloon explorer articles, and phony press clippings just so a woman at the bar would Google his fake name.",
                "takeaway": "EFFORT SCORE: 10 / 10 (Sanity: Zero)",
                "debate_prompt": "Could someone pull off the Lorenzo play today with AI?"
            },
            {
                "type": "ranking",
                "badge": "PLAY #02",
                "headline": "The 'He's Not Coming'",
                "quote": "\"Standing on top of the Empire State Building with fake binoculars.\"",
                "body": "Barney stalked romantic tourists waiting for their dates atop landmark buildings and pretended to be an empathetic stranger when their dates didn't show up. Pure emotional vulture tactics.",
                "takeaway": "UNHINGED SCORE: 9.6 / 10",
                "debate_prompt": "Was Barney an evil genius or just lonely?"
            },
            {
                "type": "ranking",
                "badge": "PLAY #03",
                "headline": "The 'Mrs. Stinsfire'",
                "quote": "\"Dressing as an elderly Scottish housekeeper to get into an all-girls dorm.\"",
                "body": "A full silicone prosthetic face, gray wig, and Scottish accent. Barney claimed it was inspired by Robin Williams, but it was essentially trespassing in makeup.",
                "takeaway": "CRINGE FACTOR: 9.9 / 10",
                "debate_prompt": "How did Barney afford movie-grade Hollywood makeup?"
            },
            {
                "type": "ranking",
                "badge": "PLAY #04",
                "headline": "The 'Ted Mosby'",
                "quote": "\"Pretending to be left at the altar to gain sympathy drinks.\"",
                "body": "Barney put on Ted's corduroy jacket, sat at the end of the bar, looked mournfully into a glass of bourbon, and claimed his bride ran off with a yoga instructor. Peak emotional manipulation.",
                "takeaway": "DISRESPECT TO TED: MAXIMUM",
                "debate_prompt": "Why did Ted let Barney keep using his name?"
            },
            {
                "type": "ranking",
                "badge": "PLAY #05",
                "headline": "The 'Robin' (The 16-Step Proposal)",
                "quote": "\"A month-long psychological gaslighting campaign culminating on a rooftop.\"",
                "body": "Step 1: Admit you still have feelings. Step 15: Robin realizes you're proposing. Step 16: She says yes. Iconic television, but in real life? A massive red flag parade.",
                "takeaway": "ROMANCE VS RED FLAG: TIE",
                "debate_prompt": "Was the 'Robin' romantic or deeply manipulative?"
            },
            {
                "type": "cta",
                "tag": "THE PLAYBOOK VERDICT",
                "headline": "Which play was Barney's absolute craziest?",
                "debate_question": "Did Barney Stinson carry the entire HIMYM franchise on his back? Tell us your favorite Barney scheme below!",
                "comment_cta": "Comment your favorite Barney play below 👇",
                "save_cta": "Save this post for your next HIMYM marathon",
                "share_cta": "Send this to your #1 wingman",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_19_tbbt_plot_holes",
        "title": "5 Big Bang Theory Plot Holes the Writers Hoped You Missed",
        "theme": "midnight_purple",
        "show": "The Big Bang Theory",
        "category": "Trivia & Continuity",
        "status": "backlog",
        "caption": "When a sitcom runs for 12 years and 279 episodes, continuity cracks are inevitable. Did you catch any of these 5 glaring plot holes? 👇\n\n#tbbt #plotholes #bigbangtheory #continuity #sheldoncooper",
        "first_comment": "Plot Hole #1 completely shatters Sheldon's entire medical backstory. Did the writers just forget?",
        "slides": [
            {
                "type": "cover",
                "tag": "THE BIG BANG THEORY",
                "eyebrow": "CONTINUITY AUDIT",
                "title": "5 Big Bang Theory Plot Holes Writers Hoped You Missed",
                "subtitle": "12 seasons of television led to some serious timeline contradictions.",
                "preview_quote": "Plot Hole #1 rewrote Sheldon's biology."
            },
            {
                "type": "ranking",
                "badge": "PLOT HOLE #01",
                "headline": "Sheldon's Mysterious Cat Allergy",
                "quote": "\"Season 1: 'I'm deathly allergic to feline dander.' Season 4: Adopts 25 cats.\"",
                "body": "In the pilot season, Sheldon refuses to be near cats due to asthma and allergies. Three seasons later, after breaking up with Amy, he fills Apartment 4A with 25 cats and names them all after Manhattan Project scientists.",
                "takeaway": "CONTRADICTION: 100%",
                "debate_prompt": "Did Sheldon's cat phase make any medical sense?"
            },
            {
                "type": "ranking",
                "badge": "PLOT HOLE #02",
                "headline": "When Did the Elevator Actually Break?",
                "quote": "\"Season 1 pilot says 2 years ago. Season 3 flashback says 7 years ago.\"",
                "body": "In early season 1 episodes, Leonard mentions the elevator broke about 2 years ago. But in Season 3's famous rocket fuel flashback, the elevator exploded in 2003—seven full years before.",
                "takeaway": "TIMELINE ERROR: 8.9 / 10",
                "debate_prompt": "Was fixing the elevator in the finale satisfying?"
            },
            {
                "type": "ranking",
                "badge": "PLOT HOLE #03",
                "headline": "Sheldon Understanding Sarcasm in Season 1",
                "quote": "\"Early Sheldon was sarcastic; later Sheldon needed a 'Sarcasm Sign.'\"",
                "body": "In the pilot episodes, Sheldon regularly deployed dry sarcasm and easily understood Leonard's jokes. By Season 4, the writers retrofitted him into someone who couldn't recognize basic figures of speech without flashcards.",
                "takeaway": "CHARACTER SHIFT: NOTICEABLE",
                "debate_prompt": "Did you prefer Season 1 Sheldon or later Sheldon?"
            },
            {
                "type": "ranking",
                "badge": "PLOT HOLE #04",
                "headline": "Leonard's Mother's Changing Specialty",
                "quote": "\"Beverly Hofstadter's psychological theories flip whenever convenient.\"",
                "body": "In early seasons, Beverly is a clinical psychiatrist who treats human emotion as pathology. Later, she claims to have raised Leonard without ever giving him a hug, yet in early references she attended his school recitals.",
                "takeaway": "CONSISTENCY: SHAKY",
                "debate_prompt": "Was Beverly the worst parent in sitcom history?"
            },
            {
                "type": "ranking",
                "badge": "PLOT HOLE #05",
                "headline": "Who Was on the Apartment 4A Lease First?",
                "quote": "\"The eternal leaseholder debate between Sheldon and Leonard.\"",
                "body": "Sheldon tells Penny he holds the master lease and Leonard is merely an occupant. But in Season 3's flashback, Leonard had to be interviewed by a previous tenant before Sheldon even agreed to let him move in.",
                "takeaway": "LEGAL CONFUSION: 9.0 / 10",
                "debate_prompt": "Who was the true owner of Apartment 4A?"
            },
            {
                "type": "cta",
                "tag": "TRIVIA VAULT",
                "headline": "Did you catch any of these plot holes?",
                "debate_question": "Do plot holes ruin a rewatch for you, or do you just ignore them for the jokes? Tell us below!",
                "comment_cta": "Drop any other plot holes you spotted below 👇",
                "save_cta": "Save this post for your next rewatch",
                "share_cta": "Share with a hardcore TBBT fan",
                "handle": "@sitcomvaultdaily"
            }
        ]
    },
    {
        "id": "cr_20_marshall_lily_debate",
        "title": "Marshall & Lily: Couple Goals or Secretly Toxic?",
        "theme": "crimson_debate",
        "show": "How I Met Your Mother",
        "category": "Relationship Debate",
        "status": "backlog",
        "caption": "Marshall and Lily were painted as the ultimate soulmates, but rewatching their relationship reveals some massive red flags. Couple goals or secretly toxic? Settle the debate below 👇\n\n#himym #howimetyourmother #marshallandlily #sitcomcouples #relationshipdebate",
        "first_comment": "San Francisco was bad, but hiding $50,000 in credit card debt before buying an apartment was wild. Thoughts?",
        "slides": [
            {
                "type": "cover",
                "tag": "HOW I MET YOUR MOTHER",
                "eyebrow": "COUPLE AUDIT",
                "title": "Marshall & Lily: Couple Goals or Secretly Toxic?",
                "subtitle": "For 9 seasons they were television's golden couple. But some of their decisions were unhinged.",
                "preview_quote": "The debate fans still fight over in 2026."
            },
            {
                "type": "ranking",
                "badge": "THE GOALS SIDE",
                "headline": "Nine Years of Unconditional Support and Joy",
                "quote": "\"A telepathic bond that survived law school, poverty, and NYC chaos.\"",
                "body": "They supported each other through career pivots, made each other laugh daily, held the friend group together, and never let temporary bar drama threaten their core devotion.",
                "takeaway": "FOUNDATION: ROCK SOLID",
                "debate_prompt": "Is their telepathic communication real couple goals?"
            },
            {
                "type": "ranking",
                "badge": "RED FLAG #01",
                "headline": "The San Francisco Wedding Abandonment",
                "quote": "\"Calling off a 9-year relationship weeks before walking down the aisle.\"",
                "body": "Lily had a crisis of identity, left Marshall broken on their apartment floor holding a carton of milk, and flew across the country for an art fellowship without giving Marshall a clear answer.",
                "takeaway": "HEARTBREAK SCORE: 10 / 10",
                "debate_prompt": "Should Marshall have taken Lily back after San Francisco?"
            },
            {
                "type": "ranking",
                "badge": "RED FLAG #02",
                "headline": "The Secret $50,000 Designer Debt",
                "quote": "\"Hiding massive financial ruin right when buying an apartment.\"",
                "body": "Lily hid thousands in credit card debt from shoe and designer dress shopping. Marshall had to abandon his dream of working in non-profit environmental law and take a soul-crushing corporate job to fix her credit.",
                "takeaway": "FINANCIAL BETRAYAL: 9.8 / 10",
                "debate_prompt": "Was Marshall forced into corporate law unfairly?"
            },
            {
                "type": "ranking",
                "badge": "RED FLAG #03",
                "headline": "Lily Sabotaging Ted's Relationships",
                "quote": "\"Planting earrings, staging fights, and playing relationship god.\"",
                "body": "Lily confessed she personally sabotaged six of Ted's relationships (including Robin) because she felt the women didn't pass her 'front porch test'. Massive boundary violation.",
                "takeaway": "MANIPULATION: 9.5 / 10",
                "debate_prompt": "Did Lily have any right to interfere with Ted's love life?"
            },
            {
                "type": "ranking",
                "badge": "RED FLAG #04",
                "headline": "The Rome vs Judgeship Showdown",
                "quote": "\"Marshall accepted a judgeship without calling Lily first.\"",
                "body": "Right as Lily was set to move the family to Rome for her dream art consultant role with The Captain, Marshall secretly accepted a judgeship in New York without consulting his wife.",
                "takeaway": "COMMUNICATION FAILURE: 9.6 / 10",
                "debate_prompt": "Whose career was more important: Rome or Judgeship?"
            },
            {
                "type": "cta",
                "tag": "THE VERDICT",
                "headline": "Couple Goals or Secretly Toxic?",
                "debate_question": "Are Marshall and Lily the gold standard of sitcom relationships, or are they romanticized? Vote in the comments below!",
                "comment_cta": "Comment 'GOALS' or 'TOXIC' below 👇",
                "save_cta": "Save this post to debate your partner",
                "share_cta": "Share with someone who loves HIMYM",
                "handle": "@sitcomvaultdaily"
            }
        ]
    }
]

def main():
    print(f"Building Carousel Backlog for Sitcom Vault Daily...")
    print(f"Total carousels defined: {len(CAROUSELS)}")
    
    # 1. Save JSON
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(CAROUSELS, f, indent=2, ensure_ascii=False)
    print(f"Saved JSON backlog: {JSON_PATH}")

    # 2. Save CSV summary
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Title", "Show", "Category", "Status", "Slide Count", "Theme", "Caption"])
        for item in CAROUSELS:
            writer.writerow([
                item["id"],
                item["title"],
                item["show"],
                item["category"],
                item["status"],
                len(item["slides"]),
                item["theme"],
                item["caption"].replace("\n", " ")[:120] + "..."
            ])
    print(f"Saved CSV backlog: {CSV_PATH}")

if __name__ == "__main__":
    main()
