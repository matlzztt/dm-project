# Character creation — hand-verified source

**This file is source, not output. Nothing regenerates it.**
`parse_chargen.py` derives `character_creation.json` from it.

Transcribed by Matheus (2026-07-31) from the Player's Guide "Vampire Traits and
Types Summary Sheet", printed p.62, whose step-by-step creation procedure runs
from there. Page references in parentheses are the book's own pointers into
*Vampire: The Masquerade* and the Player's Guide.

Like `predator_types.md`, this is prose and bullet lists in the book, not a
table.

## Repairs made to the transcribed Skills

Two dot descriptions were missing and are restored below, both checked against
the extracted text layer of the printed page rather than guessed. The parser's
"every Skill has five rated descriptions" check is what found them; without it
the parse reported zero problems while two Skills were short a rung.

| Skill | What was wrong | Fixed against |
|---|---|---|
| Medicine | The `•` before "You know basic anatomy…" was missing, so dot 1 ran into the description | core p.169 |
| Occult | Dot 1 was cut at "…the Antediluvians," — the book continues "and you may have read the Book of Nod." Dot 2 was printed with one bullet where two belong | core p.170 |

Suspected column-break splits (`Un armed`, `Carv ing`, `special ties`) are
**reported by the parser, not repaired** — see `chargen_report.md`. They are
cosmetic, they live in specialty lists and prose rather than in any number, and
rewriting a hand transcription on a frequency heuristic is a worse trade than
leaving them visible.

## Attributes

Nine Attributes, in three groups of three.

- mental: Intelligence, Wits, Resolve
- physical: Strength, Dexterity, Stamina
- social: Charisma, Manipulation, Composure

Spread, exactly:

- one at 4
- three at 3
- four at 2
- one at 1

## Secondary attributes

- health: Stamina + 3
- willpower: Composure + Resolve

## Skills

Pick one distribution:

- jack of all trades: one at 3; eight at 2; ten at 1
- balanced: three at 3; five at 2; seven at 1
- specialist: one at 4; three at 3; three at 2; three at 1

Free specialties: Academics, Craft, Performance and Science each grant one if
the character has dots in them, plus one further free specialty in any Skill
with dots.

### The 27 Skills, as the summary sheet lists them

From the same Player's Guide p.62 summary sheet as the rest of this file. This
is an **independent printing** of the Skill list — the detailed entries
transcribed further down are a different typesetting in a different chapter, so
requiring the two to agree catches a transcription slip in either. The parser
enforces it.

The odd casing (`atHletics`, `sUBterFUge`) is how small caps come out of the
text layer and is left as transcribed.

#### Physical
- athletics: Running, jumping, climbing
- brawl: Unarmed combat of all types
- craft: Crafting, building, shaping
- drive: Operating vehicles
- firearms: Using ranged weapons, such as guns and bows
- larceny: Breaking and entering, guarding against the same
- melee: Armed hand-to-hand combat
- stealth: Not being seen, heard, or recognized
- survival: Remaining alive in adverse surrounding

#### Social
- animal ken: Animal handling and communication
- etiquette: Politeness in social settings
- insight: Determining states of mind and motives
- intimidation: Getting another person to back down
- leadership: Directing and inspiring others
- performance: Expressing art in person to an audience
- persuasion: Convincing others verbally or emotionally
- streetwise: Understanding the ins and outs of criminal and urban spaces
- subterfuge: Tricking others into doing your will

#### Mental
- academics: Humanities and liberal arts, book learning
- awareness: Senses, being aware of your surroundings, spotting threats
- finance: Handling, moving, and making money
- investigation: Following clues, solving mysteries
- medicine: Healing injuries, diagnosing disease
- occult: Secret lore, both real and unreal
- politics: Diplomatic and bureaucratic acumen
- science: Knowledge and theory of the physical world
- technology: Understanding and using modern technology, computers, and online activity

SKILL SPECIALTIES A specialty represents a particular expertise in one aspect of a Skill. This is a field where a character may be especially practiced, have a special aptitude, or be engaged in deeper study. If the Storyteller decides a character is at tempting a task that falls under their specialty, the player gains one extra die for their dice pool. A character may only apply one of their specialties to a single roll. Each Skill includes sample specialties, but this list is not exhaustive. Players can consult the Storyteller to develop other specialties that more precisely model their characters. For most Skills, you can only have as many specialties as you have dots in the Skill. You should not allow specialties that are so broad that they always, or even mostly, apply to the uses of a Skill. Characters cannot take specific martial arts styles, for example, as specialties to Brawl. Since any use of Brawl could be a Muay Thai strike, taking Muay Thai as a specialty would effectively equal a free extra die in every Brawl test. Four Skills come with one automatic specialty when acquired: Craft, Academics, Science, and Performance. Characters receive one free specialty during character creation to apply to any Skill, and one more free specialty determined by their Predator type. You can buy further specialties at a cost of three experience points each

Physical Skills Physical Skills depend entirely, or at least in large part, on physical control, aptitude, or effort. Athletics Athletics allows you to outpace someone in pursuit, leap out of the way of an oncoming car, and climb and swim like a healthy, robust living person. A character can use Athletics in place of any Physical combat Skill in a conflict roll, but in that case, they never inflict any hits on their opponent, no matter how many successes they roll.

• You were always attentive in gym class and you still have a spring in your step. •• Despite being dead, you are still as fit as a mortal doing regular exercise. ••• You are fit as a fiddle and could play professional sports. Night games, at least. •••• With your parkour abilities, why would you need to turn into a bat? ••••• Olympic records await you; only a very few peak humans can achieve what you can. Vampires mistake your skill for Physical Disciplines. Specialties: Acrobatics, Archery, Climbing, Endurance, Jumping, Parkour, Swimming, Throwing

Brawl Brawl enables characters to hit their target when they swing with fist, boot, or claw. As long as you have no weapon in hand, the attack constitutes a brawl, from elegant aikijutsu to dirty street fighting. • You had a tough upbringing and had to fight to justify your place. You still have some moves. •• You received some training in hitting someone hard and accurately. ••• You more than hold your own in a scrap. •••• You either received Spetsnaz quality training, or you have spent decades of afterlife in fights. ••••• You could win MMA championships even without the use of your vampiric powers.
Specialties: Animals, Armed Mortals, Bar Fights, Grappling, Kindred, Sporting Combat, Un armed Mortals, Werewolves, While in Protean Beast Form

Craft Craft broadly encompasses artistry, creation of items and utilities from the beautiful to the functional, and arts and crafts from throwing pottery all the way to building and reinforcing your own haven. When you take this Skill, you get a free specialty. Unlike most Skills, you can have more special ties in Craft than you have dots. • You are an amateur, but you know what you are doing. •• Your craftsmanship is ad mired for its functionality. ••• Your creations can be beauti ful or horrifying, but their intent always clear. •••• Your skill is highly respected among the kine and Kindred aware of it. ••••• You are often chosen to create the focal point for parties at Elysium
Specializations: Carpentry, Carv ing, Design, Painting, Sculpting, Sewing, Weaponsmithing

Drive Anyone (except perhaps 500-year old vampires) can learn to drive a car. The Drive Skill connotes abil ity to drive fast and safely under adverse conditions or in stressful situations: to drive off-road, speed away from ambushes, win street races, and get out of chases with the Second Inquisition. • You are a cautious driver, un likely to make any mistakes. •• You can put your foot down without much fear of an ac cident, providing visibility is good. ••• You have won car chases, earning a cool reputation among the Anarchs. •••• You could be a stunt driver or the personal chauffeur of a Prince or Baron. ••••• You know cars inside and out. Few can match your skill and knowledge. Specialties: All-Terrain Vehicles, Evasion, Motorcycles, Street Racing, Stunts, Tailing, Trucks, Vintage Model

Firearms Leaving a victim with holes in their throat: full-on Second Inquisition investigation. Leaving a victim with holes in their head: just an other Saturday night in Baltimore. Cainites use Firearms not only for the human reasons (efficiency and thrill) but to preserve the Masquer ade. This Skill comprises familiar ity with small arms from holdout pistols to assault rifles. It also includes other trigger-operated weapons, such as crossbows and shoulder-fired rocket-propelled grenades. Finally, it includes cleaning, unjamming, and rapidly reloading such weapons
• You’ve fired a gun a few times, at the range or in less-formal circumstances. •• You know (and know how) to keep your weapon clean, take it apart, and reassemble it. ••• You’ve been in the shit (“seen the elephant” if you’re older than a century) and come out the other side. •••• You can handle trick shots, called shots, running shots – really anything ending in a gunshot. ••••• You’ve been practicing since the debut of the Winchester. Specialties: Crossbows, Gun Deal ing, Gunsmithing, Handloading Ammunition, Quick-Draw, Sniper, Trick Shooting

ADDING NEW SKILLS If you want to add a new Skill, go ahead and do so! However, do a little thinking about it first. New Skills take up space, not just on the character sheet, but in the players’ brains. Is the new Skill actually a better fit as a specialty of an exist ing Skill? Is the new Skill common enough in play to be worth segregating out? Maybe firing field-expedient, Hezbollah-style, steel-pipe-and-concrete mortars doesn’t seem very much like Technology to you. Modern mortars all depend on computerized targeting and fire control, though, so – how much pre-1990 artil lery firing happens in your game? Are the characters going to fly a lot of different aircraft in the chronicle, or does Helicopter Pilot play just as well as a specialty of Drive, or Jet Pilot as a specialty of Technology? Even if the chronicle might include a decent amount of a given activity, are the actions themselves that different? Remember, Skills encompass many different specialties. If one parachute jump looks a lot like the next in play, do you need to separate out HALO jumping from Parasailing, rather than just increasing Difficulty for a given jump? Even if the chronicle centers on an airborne vampire special forces team, Parachuting still probably works better as a specialty of Athletics. So let’s say you’ve got a chronicle set in Los Angeles, Mumbai, Lagos, or Seoul, and you really think at least one player character will be a director and hiding vampiric messages in movies will be a big part of the story. Is Filmmaking a big enough subject to be its own Skill? Maybe your best move here is to cobble together a Skill called Art, borrow some specialties from Academics, Performance, and Craft, and then make Filmmaking a specialty of Art. Whether your new Skill turns out to be Pilot or Art, decide whether it’s primarily Physical, Mental, or Social. Then, go look at the existing subsystems of the game to see where your new Skill slots in.
Storytellers should discourage obvious crocks such as suggested specialties in “Combat Shooting,” “Pistols,” or even “Glock 17s.” A specialty in Your Personal Signature Weapon You’ve Carried For Decades might be allow able, because if you take your personally engraved Colt balanced to your personal grip to every gunfight, you’re much more likely to drop it, have it stolen, or have its ballistic fingerprint connect you to a series of murder

Larceny This Skill entails familiarity with the tools and techniques for picking locks, planting bugs, deactivating standard burglar and car alarms, manual forgery, hot-wiring auto mobiles, or even safecracking, as well as countless forms of breaking and entering. Characters also use it for setting up “unbeatable” security systems or deducing how and where systems failed in a break-in. Ventrue probably call the skill “Security.” These days, most high-end security systems feature computer controls, video surveillance, or electronic alarms, so they might also involve the Technology Skill to defeat. • You can pick a simple lock or a careless pocket. •• You can hotwire a car or shoplift with ease. ••• You can identify the locations of security cameras and alarms so to best bypass them. •••• You can defeat a keypad, re-tool an ID card, or crack a safe. ••••• You can get into – or out of – the vault of a mul tinational bank. Specialties: Alarms, Forgery, Grand Theft Auto, Housebreaking, Lockpicking, Pickpocket, Safecrack ing, Security Analysi

Melee Use Melee to wield handheld weapons such as knives, chains, and baseball bats with prowess. A stake is a melee weapon, often found in the hands of would-be hunters • You can swing a bat or blade and mostly hit the people you intend to. •• Your clear competence with a weapon in hand should give attackers pause. ••• Your skill with a melee weapon is known throughout the domain. •••• The fools brought a gun to your knife fight. ••••• You are the domain’s weap onmaster, sought out by Kindred far and wide for your skill. Specialties: Axes, Chains, Clubs, Fencing, Disarming Blows, Gar rotes, Improvised Weapons, Knives, Stakes, Sword

Stealth Stealth allows a character to shadow a target, making vampires with this ability superlative hunt ers. They benefit from the ability to spy, sneak, and blend in with crowds when needed. • Spotting you under the cover of darkness or in camouflage proves difficult. •• You can sneak by casual ob servers and stalk unknowing victims without raising any hackles. ••• You evade patrolling guards, moving softly and hiding easily. •••• Your subtle, silent passage could make you a worthy ninja – or a worthy foe for ninja. ••••• The Children of Haqim come to you for advice on stalking and hiding, if they can find you.
Specialties: Ambushes, Crowds, Disguise, Hiding, Shadowing, Si lent Movement, Urban, Wilderness Survival Survival conveys the ability to exist in the wild and other adverse condi tions, and to return to civilization again: navigate by the stars, establish a makeshift haven, and notice werewolf signs before it’s too late. Some of its related functions apply in parks, brownfields, and other wastelands of the urban jungle. • You know the trails and wil derness around your domain. •• You spend more time out doors than inside, and you can track anyone who doesn’t possess woodcraft. ••• You can subsist outside the city, setting traps for mortals and a shelter for yourself. •••• You can thrive outside the city like the true predator you are. ••••• Gangrel run in packs with you – if they can keep up. Specialties: Desert, Hunting, Jungle, Tracking, Traps, Shelters, Urban Exploration, Woodlands 

Social Skills Social Skills operate in the space between people or between Kin dred. Although they depend on your ability and your personality, the other party’s response con tributes something to the effort. Without skill on your part, that response tends to be negative. Animal Ken Animal Ken allows you to cow, pacify, and even befriend animals. This Skill allows you to predict how an animal might react in a given situation, train a domesticat ed creature, or even try to calm or enrage animals. Without this Skill, most creatures pointedly avoid or grow aggressive around vampires. • Animals shy away from you but will not bolt or snap. •• Animals are docile around you, acting as if you aren’t there, unless you build a rap port with them. ••• Animals treat you as if you were a warm, friendly owner, unless provoked to do other wise. •••• You draw animals into your orbit. Few attacking creatures maintain their aggression ••••• You can sense an animal’s feelings and thoughts, and they can feel and act on yours. Specialties: Attack Training, Cats, Dogs, Falconry, Horses, Pacifica tion, Rats, Snakes, Stunt Training, Wolves Etiquette Etiquette is the ability to identify and respond to the social conven tions in the current scene, set new protocols, and please everyone around with your good graces. Use this Skill in both Kindred and mortal high society. • You know how to address your local ruler without caus ing a faux pas. •• You know the rules of etquette in each of the domain’s popular nightspots. ••• You impress others with your command of politeness, defer ence, and grace. •••• Your behavior sets trends, especially if you do something to buck the norm of etiquette. ••••• The Keeper of Elysium and the Harpies look to you to establish domain protocol. Specialties: Anarch, Camarilla, Celebrities, Corporate, Elysium, Feudal, One-Percenter, Secret Society Insight Insight grants you the ability to interpret body language, note subtle cues in expression and tone, and determine truth from lies. It also allows you to perceive and understand the motives behind another’s actions • You can see straight through hollow boasts. •• You pick up on the hidden emotion between humans and even sometimes between Kindred. ••• You can provide psychothera py even more effectively than someone who doesn’t want to eat their patient. •••• You are an undead lie detec tor. Only the best con artists can slip one by you. ••••• People may be books of blood, but they are printed in very large type – easy to read. Specialties: Ambitions, Desires, Detect Lies, Emotions, Empathy, Interrogation, Motives, Phobias, Vices Intimidation Intimidation is the power to bully, coerce, threaten, and strongarm your way to a social victory. Vam pires who rely on Intimidation do not hesitate to crush the wills – and occasionally the finger bones – of their foes. • You can cut a scathing insult effectively. •• You can push your way around most humans without difficulty. ••• Your swagger and your cruel behavior have earned you your reputation. •••• You're far past mere physical threats. ••••• Even fellow Kindred may step back if you step up. Specialties: Extortion, Insults, Interrogation, Physical Coercion, Staredowns, Veiled Threats Leadership Leadership grants you the abil ity to lead a crowd, command a detachment, boost the morale of your supporters, or subdue a riot. A strong Prince or Baron must possess Leadership or risk losing their throne. • You have led informal clubs before and can organize Kin dred of like mind. •• Your voice makes itself heard in council, and even your superiors sometimes listen. ••• You can command on the bat tlefield and lead your soldiers into death. •••• You can inspire the injured and dying to action, so long as you are there to lead them. ••••• Your words fill a vampire’s heart with enough strength to make it feel alive and beating. Specialties: Command, Inspira tion, Oratory, Praxis, Team Dy namics, War Pack Performance Performance covers a range of arts, from dance to poetry and comedy to storytelling. You may be an in spired performer in your own right or simply an enthusiastic student of the arts. When you take this Skill, you get a free specialty. • You are the life of the party, but you wouldn’t take your act on stage. •• You have performed for oth ers, to mixed reviews. Some love you, others hate you. ••• You are an expert student of your chosen performing art. •••• You perform your practiced art form stunningly, winning over even Toreador far and wide. ••••• Improvisation holds no ter rors for you: every night a dif ferent audience, every night a different show. Specialties: Comedy, Dance, Drama, Drums, Guitar, Keyboards, Poetry, Public Speaking, Rap, Sing ing, Violin, Wind Instruments In theory, the Storyteller could break these specialties down end lessly – can even a five-dot pop star also perform as a coloratura soprano and a country crooner? But in practice, unless the whole chronicle happens in a musical or theatrical milieu, allow broader specialties. Persuasion Use Persuasion when trying to con vince others that you know what’s best for them, and that one bite won’t hurt at all. Skilled persuaders can play on victims’ emotions and appeal to peers’ reason. Persuasion applies in law courts and princely courts, in boardrooms, barrooms, and bedrooms. • You can sell to a motivated buyer. •• You can always swing a discount or get on the inside track of the latest gossip. ••• You can always figure out a compromise in a given con flict. •••• The other side starts looking for a settlement when they see you in court, human or Kindred ••••• You may be the original silver-tongued devil. Specialties: Bargaining, Fast Talk, Interrogation, Legal Argument, Negotiation, Rhetoric Streetwise Streetwise enables characters to talk the language and negotiate the societies of the streets and the un derworld. You can understand code words and slang, interpret graffiti tags, and emulate gang signs. • You know where to score drugs and sex in your domain. •• You know which gangs oper ate in the area, including their colors and rivalries. You may have your own graffiti tag. ••• You can tell the good shit from bad, score guns, and blend in seamlessly with street people or gangbangers. •••• When gangsters say “I know a guy,” you’re who they know. ••••• You can hire, orchestrate, or arrange almost any criminal activity anywhere in your city. Specialties: Arms Dealing, Black Market, Bribery, Drugs, Fence Stolen Goods, Gangs, Graffiti, Personal Rep, Sex Trade, Urban Survival Subterfuge Subterfuge is the art of lying convincingly, spinning a yarn, and making good excuses for bad ac tions. This Skill defines your talent for intrigue, secrets, and double dealing. Subterfuge can also used for seduction and imitating mortal behavior. • You can tell believable, simple lies. •• You can hustle naive people, old and young, into giving you their things. ••• You can operate on multiple levels, telling lies intended to be uncovered to bolster other lies. •••• You can operate endlessly in deep cover: a perfect double agent. Perhaps you are! ••••• Nobody believes you have even a single dot in Subter fuge. Specialties: Bluff, Feign Mortality, Impeccable Lies, Innocence, The Long Con, Seduction Mental Skills Mental Skills depend almost entirely on specialized knowledge, as well as on the character’s core intellectual gifts. Academics Academics reflects understanding, higher education, and ability to research fields within the humanities and the liberal arts. Historical study, for instance, is hardly “just academ ic” if your immortal enemies lived – and left traces – in that period. When you take this Skill, you get a free specialty. For foreign languag es, use the Linguistics Merit (p. 179). • Basic primary and secondary education; a night class at community colleg •• Basic university education or tutelage from a mediocre mentor; a four-year degree ••• Advanced university educa tion or dedicated personal tuition; an excellent four-year degree, a doctorate •••• Advanced specialized study beyond university, learning into subjects few understand ••••• Refined and advanced schol arship, likely to be sought out for advice and tutelage Specialties: Architecture, English Literature, History of Art, History (specific Field or Period), Journal ism, Philosophy, Research, Teach ing, Theology Awareness Awareness handles your percep tions. You may spot a Child of Haqim before a strike occurs, spy a key dropped in the trash, or sense a lingering perfume. • You have a history of know ing when something is out of place. •• You can spot erratic or pattern behavior in an individual. ••• You can see through most disguises and sense concealed dangers or hidden clues. •••• Even when you are distracted, few things are beyond your notice. ••••• Your senses are those of a wild animal. Specialties: Ambushes, Camou flage, Concealed Objects, Hear ing, Instincts, Smell, Sight, Traps, Wildernes Finance Finance allows you to identify trends in the market, invest well, manipulate stock, and know when a fall is coming. It also allows you to assess – and trace – the wealth of others and broker financial deals. You can generally appraise art, property, or any other non criminal good. Ventrue value this Skill more than some Disciplines. • You can run a business and keep books. •• You can manage a corporate division or bank branch; you file impeccably plausible tax returns. ••• Thanks to international trad ing, you make a fine broker on foreign stock exchanges. •••• Investment banks follow your financial lead. You have no trouble concealing fraud. ••••• You can make money do any thing, including stick to your pockets – or crash countries. Specialties: Appraisal, Banking, Black Markets, Corporate Finance, Currency Manipulation, Fine Art, Forensic Accounting, Money Laundering, Stock Market Investigation Investigation allows you to unravel cases of mundane and mysterious means, spot clues, interpret them, and trace missing persons. Vampires find this Skill especially useful when a vessel escapes. • You love a good mystery novel and fancy yourself an amateur sleuth. •• You have a firm knowledge of criminology and the sig nature acts of local rogues. ••• You are, or could be, a de tective by trade. Nothing in a crime scene escapes you. •••• The Sheriff comes to you when unknown parties sab otage the domain’s safety. ••••• You set riddles for others and live an enigmatic exist ence few can penetrate. Specialties: Criminology, Deduc tion, Forensics, Missing Persons, Murder, Paranormal Mysteries, Traffic Analysis Medicine Medicine allows you to fix people who are broken and diagnose causes of death or sickness in a victim. It also allows you to use medical equipment, prescribe drugs, and stanch (or encourage) rapid blood flow Characters use Medicine to heal Aggravated Health damage in mortals (see p. 127). • You know basic anatomy and the difference in blood flow from a vein and an artery. You can perform CPR and other first aid. You may have been a medical student in life. •• You can comfortably treat minor traumas and illnesses and narrow down a diag nosis. You may have been a nurse or EMT in life. ••• Your training allows you to perform major operations and treat serious injuries. You may have been an internist, pediatrician, or general practitioner in life. •••• You can diagnose and treat all but the rarest of illnesses. You may have been a surgeon or specialist in life. ••••• You are a noted medical ex pert, sought out by mortals and immortals alike. Specialties: First Aid, Haematol ogy, Pathology, Pharmacy, Phle botomy, Surgery, Trauma Care, Veterinary Occult Occult represents knowledge of the mystical world, extending from the rites and practices of Freemasons and Rosicrucians, all the way to Noddist scholars and real mages. You can recognize oc cult sigils and folk-magic practices, effective or not. • You know the legends of Caine and the Antediluvians, and you may have read the Book of Nod. •• You can sift the truth from pop occult nonsense. ••• You have firsthand experience of something inexplicable, even by Kindred standards. •••• You could name most of the Antediluvians and even com prehend a Tremere ritual. ••••• Tremere and Children of Haqim consult with you on obscure lore. Specializations: Alchemy, Blood Magic, Faeries, Ghosts, Grimoires, Infernalism, Magi, Necromancy, Noddism, Parapsychology, Voudun, Werewolves Politics Politics covers diplomacy and bureaucracy: both human and Kindred. You can work with, and possibly put pressure on, city government and perhaps higher levels. Among Kindred, you know the inside scoop on which sects are dominant where, who is at war with whom, and where the bodies are buried. Literally. • You follow mortal political affairs in your regnum, and you know at least what the elders reveal about Kindred politics. •• You can apply influence at a local level, or you know who can. ••• You could run political cam paigns or political machines, or make waves in your sect as an up-and-comer. •••• You know the true personalities of the real movers and shakers, live and undead, in your area. ••••• You could guess at the unknown members of the Camarilla’s Inner Circle. Specialties: Anarchs, Camarilla, City Government, Clan (specific), Diplomacy, Media, National Poli tics, State/Provincial Politics Science Science is a broad church, cover ing everything from basic princi ples of life to the understanding of universal entropy. The laws of science govern the mortal world, and vampires who wish to rule that world study them. Levels of the Science Skill roughly match those in Aca demics, from “some college” to “world-famous scholar.” Also like Academics, characters with a rat ing in Science get a free specialty. • You dabble in the sciences and understand the prin ciples behind the building blocks of life. •• You can accurately explain the competing scientific theories of the Embrace to another vampire. ••• You make an excellent scientific manager; you can run a laboratory, interpret scientific findings, and get up to speed on scientific research in most fields. You can repair scientific equip ment. •••• You are an expert in your field and in those allied to it••••• Few peers match your understanding, and others come to you for guidance. Specialties: Astronomy, Biol ogy, Chemistry, Demolitions, Engineering, Genetics, Geology, Mathematics, Physics Technology As a Skill, Technology acts as something of a moving target; it governs the operation and understanding of “technical developments most vampires find mystifying.” In 1870, it might have governed steam engines and electricity; these nights, it governs computers and computer systems. Of course, now computers govern almost everything – including steam turbines in power plants and electrical systems in office buildings. • You know how to upgrade a home PC and keep it pro tected from viruses. •• You can conceal your IP, operate drones, and fake a digital photograph. ••• You can create and unleash your own viruses without fear of detection. •••• The Prince might call you per sonally to manage cybersecu rity for their domain. ••••• On the internet, nobody knows you’re a vampire – or that you’re there at all. Specializations: Artillery, Coding, Computer Building, Data Min ing, Hacking, Networks, Phones, Surveillance Systems

## Disciplines

- clan: choose two of your clan's Disciplines; two dots in one, one dot in the other
- caitiff: choose any two Disciplines; two dots in one, one dot in the other
- thin-blood: no intrinsic Disciplines; one dot of Thin-Blood Alchemy if the character takes the Thin-Blood Alchemist Merit

One power per dot, chosen from the levels the character has. A higher-level
power may be exchanged downward but not upward: two dots allows one level 1 and
one level 2, or two level 1 powers — never two level 2.

## Advantages

- advantage points: 7
- flaw points: 2
- Advantages and Flaws gained from the Predator type do not count against these.
- thin-blood: between one and three Thin-Blood Merits, and the same number of Thin-Blood Flaws

## Beliefs

- convictions: one to three (zero is allowed, but Humanity burns much faster)
- touchstones: one per Conviction

## Humanity

- base: 7
- then apply any Predator type modifier

## Generation and Blood Potency

| Age category | Embraced | Generation | Blood Potency | Extra |
|---|---|---|---|---|
| Childer | within the last 15 years | 12th or 13th | 1 | — |
| Childer (thin-blood) | within the last 15 years | 14th, 15th or 16th | 0 | — |
| Neonate | between 1940 and a decade ago | 12th or 13th | 1 | 15 experience |
| Ancilla | between 1780 and 1940 | 10th or 11th | 2 | +2 Advantage dots, +2 Flaw dots, −1 Humanity, 35 experience |

Childer is the default. Anything older requires the Storyteller and the other
players to agree.

## Sect, by clan

Any individual vampire may belong to any sect; this is the majority breakdown
only, and a coterie usually shares one sect officially.

- camarilla: Banu Haqim, Lasombra, Malkavian, Nosferatu, Toreador, Tremere, Ventrue, dissident Brujah and Gangrel
- anarch: Brujah, Gangrel, Ministry, some Caitiff, dissidents from Camarilla clans
- unaligned: Hecata, rogue Lasombra, Ravnos, Salubri, Thin-Blooded, Tzimisce, some Caitiff

## Castoffs

- caitiff: any two Disciplines for starter powers. Bane: Outcast — Disciplines improve more slowly than other vampires.
- thin-blooded: Thin-Blood Alchemy available; Discipline matching the Resonance of the last blood they drank. No Bane as such (Vampire: The Masquerade, pp.111–113).
